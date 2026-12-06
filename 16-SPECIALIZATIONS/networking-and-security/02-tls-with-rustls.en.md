---
id: tls-with-rustls
type: lesson
title: "TLS with rustls"
level: advanced
status: review
prerequisites: [tcp-and-udp, tokio, error-trait-and-conversion]
edition: 2024
source_hash: "34429fd87bad"
---

# TLS with rustls

TLS encrypts a TCP connection and proves to the client that the other side is exactly the server it meant to reach. `rustls` is an implementation of TLS 1.2 and 1.3 in Rust. It doesn't pull in OpenSSL, builds without system libraries and leaves outdated algorithms off by default. `reqwest`, `hyper`, `tonic`, `quinn` and many servers use it. In this lesson you'll open a secure connection by hand, see what a certificate verification error looks like, and set up a server.

## What you will learn

- Understand what a TLS client verifies and why the server name is needed.
- Connect to a server over TLS on top of a `TcpStream`.
- Run a TLS server on Tokio with a certificate and key from PEM files.
- Choose a crypto provider and root certificates.

## What the client verifies

During the handshake the server sends a certificate chain. The client checks three things. First, the chain is signed by a certificate authority from the trusted root list. Second, the certificate hasn't expired. Third, the certificate names the host the client connected to. Without the third check, anyone holding a genuine certificate for their own domain could pose as your bank. That's why `rustls` requires a server name (`ServerName`) when creating a connection and sends it to the server itself in the SNI extension.

## Client

```toml
[dependencies]
rustls = { version = "0.23", default-features = false, features = ["ring", "std", "tls12"] }
webpki-roots = "1"
```

<!-- editorial: ignore-reason contacts an external server over the network; built and run with rustls 0.23.47 and webpki-roots 1.0.12, and the output is shown below -->

```rust,ignore
use std::io::{Read, Write};
use std::net::TcpStream;
use std::sync::Arc;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    // Root certificates from the Mozilla bundle embedded in the webpki-roots crate.
    let roots = rustls::RootCertStore::from_iter(webpki_roots::TLS_SERVER_ROOTS.iter().cloned());
    let config = rustls::ClientConfig::builder()
        .with_root_certificates(roots)
        .with_no_client_auth();

    let host = "www.rust-lang.org";
    let server_name = host.try_into()?; // the name that must appear in the certificate
    let conn = rustls::ClientConnection::new(Arc::new(config), server_name)?;
    let sock = TcpStream::connect((host, 443))?;
    let mut tls = rustls::StreamOwned::new(conn, sock);

    // The handshake happens on the first write.
    write!(tls, "GET / HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n")?;
    let mut response = Vec::new();
    tls.read_to_end(&mut response)?;

    let text = String::from_utf8_lossy(&response);
    println!("{}", text.lines().next().unwrap_or_default());
    println!("{:?}", tls.conn.protocol_version());
    println!("{:?}", tls.conn.negotiated_cipher_suite().map(|s| s.suite()));
    Ok(())
}
```

Output from a run on December 6, 2026:

```text
HTTP/1.1 301 Moved Permanently
Some(TLSv1_3)
Some(TLS13_AES_128_GCM_SHA256)
```

`StreamOwned` combines the TLS state and the socket into one object that implements `Read` and `Write`. Code working with the stream doesn't know the data is encrypted. The cipher suite and protocol version are chosen by client and server during the handshake, and another server may pick different ones.

If you replace the name in `server_name` with `"example.com"` but connect to the same address, the handshake fails. Here's the output of that run (the name list is shortened):

```text
Error: Custom { kind: InvalidData, error: InvalidCertificate(NotValidForNameContext { expected: DnsName("example.com"), presented: ["DnsName(\"*.github.com\")", ...] }) }
```

At that moment `www.rust-lang.org` was serving its hosting provider's certificate with other names, and the client expected `example.com`. The error happens before the first byte of the request is sent.

## A server on Tokio

The server needs a certificate and a private key. For local development they're issued with the `mkcert` tool or the `rcgen` crate; in production, through Let's Encrypt.

<!-- editorial: ignore-reason needs the tokio, tokio-rustls and rustls crates with the ring feature, plus cert.pem and key.pem files; types were checked with cargo check using tokio-rustls 0.26.6 and rustls 0.23.47 -->

```rust,ignore
use std::sync::Arc;
use rustls::pki_types::{CertificateDer, PrivateKeyDer, pem::PemObject};
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::TcpListener;
use tokio_rustls::TlsAcceptor;

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let certs = CertificateDer::pem_file_iter("cert.pem")?.collect::<Result<Vec<_>, _>>()?;
    let key = PrivateKeyDer::from_pem_file("key.pem")?;
    let config = rustls::ServerConfig::builder()
        .with_no_client_auth()
        .with_single_cert(certs, key)?;
    let acceptor = TlsAcceptor::from(Arc::new(config));

    let listener = TcpListener::bind("127.0.0.1:8443").await?;
    loop {
        let (tcp, _) = listener.accept().await?;
        let acceptor = acceptor.clone();
        tokio::spawn(async move {
            // Handshake inside the task: a slow client doesn't hold up accept.
            let Ok(mut tls) = acceptor.accept(tcp).await else { return };
            let mut buf = [0u8; 1024];
            if let Ok(n) = tls.read(&mut buf).await {
                let _ = tls.write_all(&buf[..n]).await;
            }
        });
    }
}
```

`TlsAcceptor` turns an accepted `TcpStream` into a `TlsStream` that implements `AsyncRead` and `AsyncWrite`. From there you work with it like an ordinary Tokio socket. To make the server speak HTTP/2, add `b"h2"` to `config.alpn_protocols`. For mutual authentication (mTLS), where the server also checks the client's certificate, use `with_client_cert_verifier` instead of `with_no_client_auth`.

## Provider and roots

`rustls` contains no cryptography of its own. A provider supplies it: `aws-lc-rs` (the default feature) or `ring`. `aws-lc-rs` supports more algorithms, including post-quantum key exchange, but building it requires CMake and a C compiler. `ring` builds more easily. If both are enabled, you have to pick the provider explicitly with `CryptoProvider::install_default`.

Root certificates can come from two places. `webpki-roots` embeds Mozilla's list in the program: it works the same everywhere but only updates along with the dependency. `rustls-platform-verifier` uses the operating system's store and respects corporate certificates an administrator added to the system.

## Common mistakes

Disabling certificate verification to make a self-signed certificate "work". In `rustls` that takes a deliberate `ServerCertVerifier` implementation, and such code sooner or later ends up in production. Instead, add your own root certificate to the `RootCertStore` or use `mkcert`.

Connecting by IP address and passing the same IP as the `ServerName`. Public certificates are almost never issued for IPs. Pass the domain name, even if the socket was opened by address.

Doing the handshake in the `accept` loop rather than in a separate task. One slow client stops all the others from being accepted.

## Exercises

1. Run the client against `rust-lang.org` without `www` and see what status the server returns.
2. Issue a certificate for `localhost` with `rcgen` or `mkcert`, run the server from the lesson and connect to it with the client, adding your root to the `RootCertStore`.
3. Turn on ALPN in the server with `h2` and `http/1.1` and print which protocol the client chose (`alpn_protocol()`).

## Sources

- [rustls crate documentation](https://docs.rs/rustls)
- [tokio-rustls crate documentation](https://docs.rs/tokio-rustls)
- [RFC 8446: TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446)
- [webpki-roots crate documentation](https://docs.rs/webpki-roots)
- [rustls-platform-verifier crate documentation](https://docs.rs/rustls-platform-verifier)
