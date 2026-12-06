---
id: cryptography-crates
type: lesson
title: "Cryptography crates"
level: advanced
status: review
prerequisites: [tls-with-rustls, error-trait-and-conversion, essential-crates]
edition: 2024
source_hash: "61dd45bc7ede"
---

# Cryptography crates

The main rule of applied cryptography: don't invent your own. Not an algorithm, not a protocol, not "simple XOR encryption with a key". Your job is to pick a ready-made, vetted construction and not make a mistake using it. The mistakes are usually not in the math but around it: reusing a nonce, comparing signatures with `==`, a fast hash for passwords. This lesson collects the crates that cover the typical tasks and the rules without which they don't protect anything.

## What you will learn

- Choose a primitive for the task: hash, HMAC, AEAD, password hash, signature.
- Use `sha2` from RustCrypto and `ring`.
- Understand why constant-time comparison and wiping secrets from memory matter.
- Get cryptographically secure random numbers.

## Which task, which primitive

| Task | Primitive | Crates |
|---|---|---|
| Checksum, content addressing | Hash: SHA-256, BLAKE3 | `sha2`, `blake3` |
| Make sure a message isn't forged (shared secret) | HMAC | `hmac`, `ring::hmac` |
| Encrypt data | AEAD: ChaCha20-Poly1305, AES-256-GCM | `chacha20poly1305`, `aes-gcm`, `ring::aead` |
| Store passwords | A slow salted hash: Argon2id, PBKDF2 | `argon2`, `ring::pbkdf2` |
| A signature verifiable without the secret | Ed25519, ECDSA | `ed25519-dalek`, `ring::signature` |
| Random keys, nonces, tokens | The operating system's CSPRNG | `getrandom`, `rand`, `ring::rand` |

Two ecosystems cover almost everything. RustCrypto is a set of separate pure-Rust crates with shared traits (`Digest`, `Aead`, `Mac`). `ring` is a single crate with a narrow set of vetted algorithms and assembly implementations from BoringSSL. `aws-lc-rs` offers a `ring`-compatible API on top of AWS-LC. It's the option for those who need FIPS certification.

## Hash

<!-- editorial: ignore-reason needs the sha2 and hex crates; built and run with sha2 0.11.3 and hex 0.4.3, and the output is shown below -->

```rust,ignore
use sha2::{Digest, Sha256};

fn main() {
    let digest = Sha256::digest(b"hello");
    println!("{}", hex::encode(digest));

    // Streaming hashing: data can be fed in pieces.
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

A hash doesn't protect against forgery by itself: whoever changed the data will recompute the hash too. It's good for checking a file against a checksum obtained from a trusted source. To protect a message you need HMAC or a signature.

## HMAC, AEAD and passwords with ring

<!-- editorial: ignore-reason needs the ring crate; built and run with ring 0.17.14 in the release profile, and the output is shown below -->

```rust,ignore
use ring::aead::{Aad, CHACHA20_POLY1305, LessSafeKey, Nonce, UnboundKey};
use ring::rand::{SecureRandom, SystemRandom};
use ring::{hmac, pbkdf2};
use std::num::NonZeroU32;

fn main() -> Result<(), ring::error::Unspecified> {
    let rng = SystemRandom::new();

    // HMAC: signing a message with a shared secret.
    let key = hmac::Key::generate(hmac::HMAC_SHA256, &rng)?;
    let tag = hmac::sign(&key, b"amount=100&to=alice");
    println!("HMAC верен: {}", hmac::verify(&key, b"amount=100&to=alice", tag.as_ref()).is_ok());
    println!("HMAC подделки: {}", hmac::verify(&key, b"amount=900&to=alice", tag.as_ref()).is_ok());

    // AEAD: encryption with integrity checking.
    let mut key_bytes = [0u8; 32];
    rng.fill(&mut key_bytes)?;
    let key = LessSafeKey::new(UnboundKey::new(&CHACHA20_POLY1305, &key_bytes)?);

    let mut nonce_bytes = [0u8; 12];
    rng.fill(&mut nonce_bytes)?; // a nonce never repeats for one key
    let mut data = b"secret message".to_vec();
    key.seal_in_place_append_tag(Nonce::assume_unique_for_key(nonce_bytes), Aad::empty(), &mut data)?;
    println!("шифротекст + тег: {} байт", data.len());

    let mut tampered = data.clone();
    tampered[0] ^= 1; // corrupt one bit
    let bad = key.open_in_place(Nonce::assume_unique_for_key(nonce_bytes), Aad::empty(), &mut tampered);
    println!("изменённый шифротекст: {}", if bad.is_ok() { "принят" } else { "отвергнут" });

    let plain = key.open_in_place(Nonce::assume_unique_for_key(nonce_bytes), Aad::empty(), &mut data)?;
    println!("расшифровано: {}", String::from_utf8_lossy(plain));

    // Password hash: a slow salted function.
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

What matters here:

- `hmac::verify` compares tags in constant time. A comparison with `==` stops at the first mismatched byte, and from the response time an attacker can guess the tag byte by byte.
- AEAD appends a 16-byte tag to the ciphertext (14 message bytes + 16 = 30) and checks it on decryption. Changing a single bit is detected, and `open_in_place` returns an error instead of corrupted data. Encryption without authentication (bare AES-CTR or ChaCha20) can't do this.
- A nonce must never repeat for the same key. A repeated nonce in ChaCha20-Poly1305 or AES-GCM reveals the XOR of two plaintexts and allows forging messages. A random 96-bit nonce is safe up to roughly 2³² messages per key. For more, use a counter or XChaCha20-Poly1305 with a 192-bit nonce. The `LessSafeKey` name in `ring` reminds you that nonce uniqueness is your responsibility.
- The password is hashed with a slow salted function. The salt makes precomputed tables useless, and 600,000 iterations of PBKDF2-HMAC-SHA256 (the OWASP recommendation) slow down guessing. For new systems OWASP recommends Argon2id (the `argon2` crate): it needs a lot of memory and speeds up poorly on GPUs.

## Constant-time comparison

Why `==` is dangerous is visible in a simple implementation. The function below never leaves the loop early: its time doesn't depend on where the first difference is.

```rust
/// Comparison without an early exit: the time depends only on the length.
fn ct_eq(a: &[u8], b: &[u8]) -> bool {
    if a.len() != b.len() {
        return false; // the tag length isn't secret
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

That's enough for a teaching example. But the optimizer is allowed to turn such a loop back into an early exit, so in real code use `subtle::ConstantTimeEq` or the verification functions of the cryptography crates themselves. They take measures against such optimizations.

## Secrets in memory

A key left in freed memory can end up in a process dump or the swap file. The `zeroize` crate wipes a buffer on drop: wrap the key in `Zeroizing<[u8; 32]>` or derive `ZeroizeOnDrop` for your struct. Many RustCrypto key types do this themselves. Don't print secrets through `Debug`: implement it by hand, printing `[hidden]`, or use the `secrecy` crate.

## Random numbers

Keys, nonces, session tokens and salts need a cryptographically secure generator that gets entropy from the operating system: `getrandom::fill`, `ring::rand::SystemRandom`, or a `rand` generator built on the system source. Generators with a fixed seed (`StdRng::seed_from_u64`) are for reproducible tests and simulations, not for secrets.

## Common mistakes

Hashing passwords with SHA-256, even with a salt. SHA-256 is fast, and a graphics card tries an enormous number of guesses per second. You need a slow function: Argon2id, scrypt or PBKDF2 with a high iteration count.

Using the same nonce to encrypt different messages with one key, for example a zero nonce "because the key is random anyway".

Encrypting without authentication and checking integrity separately (or not at all). Use AEAD: it does both steps correctly and in the right order.

Choosing a crate by its star count. Check whether it has had an independent audit, whether it's maintained, and whether large projects use it. Audits of RustCrypto and `ring` are published.

## Exercises

1. Compute the SHA-256 of a file by reading it in 64 KiB blocks through `hasher.update`, and compare the result with `sha256sum`.
2. Make a password reset link token: 32 random bytes encoded as URL-safe Base64. Store only its hash in the database. Explain why a hash is enough here and no salt is needed.
3. Implement file encryption with ChaCha20-Poly1305 where the nonce is written at the start of the file and the file name is passed as associated data (`Aad`). Check that a renamed file doesn't decrypt.

## Sources

- [RustCrypto on GitHub](https://github.com/RustCrypto)
- [ring crate documentation](https://docs.rs/ring)
- [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [subtle crate documentation](https://docs.rs/subtle)
- [zeroize crate documentation](https://docs.rs/zeroize)
