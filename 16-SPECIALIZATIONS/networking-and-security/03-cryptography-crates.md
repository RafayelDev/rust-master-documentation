---
id: cryptography-crates
type: lesson
title: "Криптографические крейты"
level: advanced
status: review
prerequisites: [tls-with-rustls, error-trait-and-conversion, essential-crates]
edition: 2024
---

# Криптографические крейты

Главное правило прикладной криптографии: не изобретайте свою. Ни алгоритм, ни протокол, ни «простое шифрование XOR-ом с ключом». Ваша задача — выбрать готовую проверенную конструкцию и не ошибиться в её использовании. Ошибки обычно не в математике, а вокруг неё: повторное использование nonce, сравнение подписей через `==`, быстрый хеш для паролей. В этом уроке собраны крейты, которые закрывают типовые задачи, и правила, без которых они не защищают.

## Что вы узнаете

- Выбирать примитив под задачу: хеш, HMAC, AEAD, хеш пароля, подпись.
- Пользоваться `sha2` из RustCrypto и `ring`.
- Понимать, зачем нужны сравнение за постоянное время и затирание секретов в памяти.
- Получать криптографически стойкие случайные числа.

## Какая задача — какой примитив

| Задача | Примитив | Крейты |
|---|---|---|
| Контрольная сумма, адресация по содержимому | Хеш: SHA-256, BLAKE3 | `sha2`, `blake3` |
| Убедиться, что сообщение не подделано (общий секрет) | HMAC | `hmac`, `ring::hmac` |
| Зашифровать данные | AEAD: ChaCha20-Poly1305, AES-256-GCM | `chacha20poly1305`, `aes-gcm`, `ring::aead` |
| Хранить пароли | Медленный хеш с солью: Argon2id, PBKDF2 | `argon2`, `ring::pbkdf2` |
| Подпись, проверяемая без секрета | Ed25519, ECDSA | `ed25519-dalek`, `ring::signature` |
| Случайные ключи, nonce, токены | ГПСЧ операционной системы | `getrandom`, `rand`, `ring::rand` |

Две экосистемы покрывают почти всё. RustCrypto — набор отдельных крейтов на чистом Rust с общими трейтами (`Digest`, `Aead`, `Mac`). `ring` — один крейт с узким набором проверенных алгоритмов и ассемблерными реализациями из BoringSSL. `aws-lc-rs` предоставляет API, совместимый с `ring`, поверх AWS-LC. Это вариант для тех, кому нужна сертификация FIPS.

## Хеш

<!-- editorial: ignore-reason нужны крейты sha2 и hex; собран и запущен с sha2 0.11.3 и hex 0.4.3, вывод приведён ниже -->

```rust,ignore
use sha2::{Digest, Sha256};

fn main() {
    let digest = Sha256::digest(b"hello");
    println!("{}", hex::encode(digest));

    // Потоковое хеширование: данные можно подавать частями.
    let mut hasher = Sha256::new();
    hasher.update(b"hel");
    hasher.update(b"lo");
    println!("{}", hex::encode(hasher.finalize()) == hex::encode(digest));
}
```

```text
2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824
true
```

Хеш не защищает от подделки сам по себе: тот, кто изменил данные, пересчитает и хеш. Он годится, чтобы проверить файл по контрольной сумме, полученной из надёжного источника. Для защиты сообщения нужен HMAC или подпись.

## HMAC, AEAD и пароли на ring

<!-- editorial: ignore-reason нужен крейт ring; собран и запущен с ring 0.17.14 в профиле release, вывод приведён ниже -->

```rust,ignore
use ring::aead::{Aad, CHACHA20_POLY1305, LessSafeKey, Nonce, UnboundKey};
use ring::rand::{SecureRandom, SystemRandom};
use ring::{hmac, pbkdf2};
use std::num::NonZeroU32;

fn main() -> Result<(), ring::error::Unspecified> {
    let rng = SystemRandom::new();

    // HMAC: подпись сообщения общим секретом.
    let key = hmac::Key::generate(hmac::HMAC_SHA256, &rng)?;
    let tag = hmac::sign(&key, b"amount=100&to=alice");
    println!("HMAC верен: {}", hmac::verify(&key, b"amount=100&to=alice", tag.as_ref()).is_ok());
    println!("HMAC подделки: {}", hmac::verify(&key, b"amount=900&to=alice", tag.as_ref()).is_ok());

    // AEAD: шифрование с проверкой целостности.
    let mut key_bytes = [0u8; 32];
    rng.fill(&mut key_bytes)?;
    let key = LessSafeKey::new(UnboundKey::new(&CHACHA20_POLY1305, &key_bytes)?);

    let mut nonce_bytes = [0u8; 12];
    rng.fill(&mut nonce_bytes)?; // nonce не повторяется для одного ключа
    let mut data = b"secret message".to_vec();
    key.seal_in_place_append_tag(Nonce::assume_unique_for_key(nonce_bytes), Aad::empty(), &mut data)?;
    println!("шифротекст + тег: {} байт", data.len());

    let mut tampered = data.clone();
    tampered[0] ^= 1; // испортить один бит
    let bad = key.open_in_place(Nonce::assume_unique_for_key(nonce_bytes), Aad::empty(), &mut tampered);
    println!("изменённый шифротекст: {}", if bad.is_ok() { "принят" } else { "отвергнут" });

    let plain = key.open_in_place(Nonce::assume_unique_for_key(nonce_bytes), Aad::empty(), &mut data)?;
    println!("расшифровано: {}", String::from_utf8_lossy(plain));

    // Хеш пароля: медленная функция с солью.
    let mut salt = [0u8; 16];
    rng.fill(&mut salt)?;
    let iterations = NonZeroU32::new(600_000).unwrap();
    let mut stored = [0u8; 32];
    pbkdf2::derive(pbkdf2::PBKDF2_HMAC_SHA256, iterations, &salt, b"correct horse", &mut stored);
    let ok = pbkdf2::verify(pbkdf2::PBKDF2_HMAC_SHA256, iterations, &salt, b"correct horse", &stored).is_ok();
    let wrong = pbkdf2::verify(pbkdf2::PBKDF2_HMAC_SHA256, iterations, &salt, b"Correct horse", &stored).is_ok();
    println!("пароль верный: {ok}, с ошибкой в регистре: {wrong}");
    Ok(())
}
```

```text
HMAC верен: true
HMAC подделки: false
шифротекст + тег: 30 байт
изменённый шифротекст: отвергнут
расшифровано: secret message
пароль верный: true, с ошибкой в регистре: false
```

Что здесь важно:

- `hmac::verify` сравнивает теги за постоянное время. Сравнение через `==` останавливается на первом несовпавшем байте, и по времени ответа атакующий может подбирать тег побайтно.
- AEAD добавляет к шифротексту 16-байтовый тег (14 байт сообщения + 16 = 30) и при расшифровке проверяет его. Изменение одного бита обнаруживается, и `open_in_place` возвращает ошибку вместо испорченных данных. Шифрование без аутентификации (голый AES-CTR или ChaCha20) так не умеет.
- Nonce для одного ключа не должен повторяться никогда. Повтор nonce в ChaCha20-Poly1305 или AES-GCM раскрывает XOR двух открытых текстов и позволяет подделывать сообщения. Случайный 96-битный nonce безопасен примерно до 2³² сообщений на ключ. Для большего числа используйте счётчик или XChaCha20-Poly1305 с 192-битным nonce. Имя `LessSafeKey` в `ring` напоминает, что за уникальность nonce отвечаете вы.
- Пароль хешируется медленной функцией с солью. Соль делает бесполезными заранее посчитанные таблицы, а 600 000 итераций PBKDF2-HMAC-SHA256 (рекомендация OWASP) замедляют перебор. Для новых систем OWASP рекомендует Argon2id (крейт `argon2`), он требует много памяти и плохо ускоряется на GPU.

## Сравнение за постоянное время

Почему `==` опасен, видно на простой реализации. Функция ниже не выходит из цикла досрочно: её время не зависит от того, где находится первое расхождение.

```rust
/// Сравнение без досрочного выхода: время зависит только от длины.
fn ct_eq(a: &[u8], b: &[u8]) -> bool {
    if a.len() != b.len() {
        return false; // длина тега не секрет
    }
    a.iter().zip(b).fold(0u8, |acc, (x, y)| acc | (x ^ y)) == 0
}

let expected = [0x3a, 0x91, 0x07, 0xc4];
println!("{}", ct_eq(&expected, &[0x3a, 0x91, 0x07, 0xc4]));
println!("{}", ct_eq(&expected, &[0x3a, 0x91, 0x07, 0xc5]));
println!("{}", ct_eq(&expected, &[0x00, 0x91, 0x07, 0xc4]));
```

```output
true
false
false
```

Для учебного примера этого достаточно. Но оптимизатор вправе превратить такой цикл обратно в досрочный выход, поэтому в настоящем коде используйте `subtle::ConstantTimeEq` или функции проверки из самих криптографических крейтов. В них приняты меры против таких оптимизаций.

## Секреты в памяти

Ключ, оставшийся в освобождённой памяти, может попасть в дамп процесса или файл подкачки. Крейт `zeroize` затирает буфер при уничтожении: оберните ключ в `Zeroizing<[u8; 32]>` или выведите `ZeroizeOnDrop` для своей структуры. Многие типы ключей RustCrypto делают это сами. Не печатайте секреты через `Debug`: реализуйте его вручную, выводя `[скрыто]`, или используйте крейт `secrecy`.

## Случайные числа

Для ключей, nonce, токенов сессий и соли нужен криптографически стойкий генератор, получающий энтропию от операционной системы: `getrandom::fill`, `ring::rand::SystemRandom` или генератор из `rand`, построенный на системном источнике. Генераторы с фиксированным начальным значением (`StdRng::seed_from_u64`) нужны для воспроизводимых тестов и симуляций, но не для секретов.

## Типичные ошибки

Хешировать пароли через SHA-256, даже с солью. SHA-256 быстрый, и видеокарта перебирает огромное число вариантов в секунду. Нужна медленная функция: Argon2id, scrypt или PBKDF2 с большим числом итераций.

Использовать один и тот же nonce при шифровании разных сообщений одним ключом, например нулевой nonce «потому что ключ всё равно случайный».

Шифровать без аутентификации и проверять целостность отдельно (или не проверять). Используйте AEAD: он делает оба шага правильно и в нужном порядке.

Выбирать крейт по числу звёзд. Проверьте, проходил ли он независимый аудит, поддерживается ли и используется ли в крупных проектах. Аудиты RustCrypto и `ring` опубликованы.

## Упражнения

1. Посчитайте SHA-256 файла, читая его блоками по 64 КиБ через `hasher.update`, и сравните результат с `sha256sum`.
2. Сделайте токен для ссылки сброса пароля: 32 случайных байта, закодированных в URL-safe Base64. Храните в базе только его хеш. Объясните, почему хеша здесь достаточно, а соль не нужна.
3. Реализуйте шифрование файла с ChaCha20-Poly1305, где nonce записывается в начало файла, а имя файла передаётся как associated data (`Aad`). Проверьте, что переименованный файл не расшифровывается.

## Источники

- [RustCrypto на GitHub](https://github.com/RustCrypto)
- [Документация крейта ring](https://docs.rs/ring)
- [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [Документация крейта subtle](https://docs.rs/subtle)
- [Документация крейта zeroize](https://docs.rs/zeroize)
