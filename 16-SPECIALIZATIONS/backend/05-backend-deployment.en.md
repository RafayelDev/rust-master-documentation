---
id: backend-deployment
type: lesson
title: "Building and deploying a service"
level: intermediate
status: review
prerequisites: [http-with-axum, observability-with-tracing, cross-compilation, os-interfaces]
edition: 2024
source_hash: "6483a33a3d69"
---

# Building and deploying a service

A Rust service builds into a single executable with no interpreter or virtual machine. That simplifies deployment: a container can hold just the binary and certificates, and the image weighs tens of megabytes instead of hundreds. The difficulties lie elsewhere: the build is slow, and without caching every image build compiles all dependencies again. This lesson builds a Docker image and sets up health checks and graceful shutdown.

## What you will learn

- Write a multi-stage Dockerfile with dependency caching.
- Choose a base image: distroless, Alpine with musl, or scratch.
- Add health check endpoints and graceful shutdown on `SIGTERM`.
- Configure the service through environment variables and write logs to stdout.

## Dockerfile

```dockerfile
# Stage 1: a dependency plan for caching.
FROM rust:1.92-bookworm AS chef
RUN cargo install cargo-chef --locked
WORKDIR /app

FROM chef AS planner
COPY . .
RUN cargo chef prepare --recipe-path recipe.json

# Stage 2: build dependencies (cached until Cargo.lock changes), then the application.
FROM chef AS builder
COPY --from=planner /app/recipe.json recipe.json
RUN cargo chef cook --release --recipe-path recipe.json
COPY . .
RUN cargo build --release --locked --bin notes-service

# Stage 3: a minimal image to run.
FROM gcr.io/distroless/cc-debian12:nonroot
COPY --from=builder /app/target/release/notes-service /usr/local/bin/notes-service
EXPOSE 3000
ENV RUST_LOG=info
ENTRYPOINT ["/usr/local/bin/notes-service"]
```

Docker caches layers: if a file copied with `COPY` hasn't changed, the next step isn't run again. Without `cargo-chef`, any change in `src/` invalidates the `cargo build` layer, and all dependencies are compiled from scratch. `cargo chef cook` builds only the dependencies from `recipe.json`, which changes only together with `Cargo.toml` and `Cargo.lock`.

`--locked` forbids Cargo from changing `Cargo.lock` during the build: the image gets exactly the versions checked in CI.

## The base image

| Image | Size | Comment |
|---|---|---|
| `distroless/cc` | about 20–30 MB | glibc and libgcc, no shell or package manager |
| `debian:bookworm-slim` | about 75 MB | Has a shell for debugging, more vulnerabilities for scanners |
| `alpine` + a build for `x86_64-unknown-linux-musl` | about 10 MB | musl; the musl allocator is slower, often replaced with `mimalloc` |
| `scratch` + a static musl binary | the binary's size | Nothing but your file; add CA certificates for outgoing HTTPS |

A binary built in `rust:bookworm` is linked against that Debian version's glibc; run it on an image with the same or a newer glibc. The `nonroot` tag runs the process as a non-root user, which limits the damage if it's compromised.

## Health and shutdown

An orchestrator (Kubernetes, Nomad, ECS) asks the service about its state in two ways:

- liveness: "is the process alive?" A simple `GET /health` returns 200. If there's no answer, the container is restarted.
- readiness: "ready to take traffic?" `GET /ready` checks the database connection and returns 503 until the service is ready. Traffic isn't routed to it, but there's no restart.

On stop, Kubernetes sends `SIGTERM` and waits `terminationGracePeriodSeconds` (30 seconds by default). The service must stop accepting new connections and finish the current requests. In axum that's `with_graceful_shutdown` with a future that waits for `SIGTERM` or Ctrl+C:

<!-- editorial: ignore-reason needs the tokio crate with the signal feature and tracing -->

```rust,ignore
async fn shutdown_signal() {
    let ctrl_c = async { tokio::signal::ctrl_c().await.expect("обработчик Ctrl+C") };
    #[cfg(unix)]
    let terminate = async {
        tokio::signal::unix::signal(tokio::signal::unix::SignalKind::terminate())
            .expect("обработчик SIGTERM")
            .recv()
            .await;
    };
    #[cfg(not(unix))]
    let terminate = std::future::pending::<()>();

    tokio::select! {
        _ = ctrl_c => {},
        _ = terminate => {},
    }
    tracing::info!("получен сигнал остановки");
}
```

## Configuration and logs

Configuration comes from environment variables: the database address, the port, the log level. Secrets (passwords, keys) are injected by the orchestrator from a secret store, not baked into the image. Logs are written to stdout as JSON; the platform collects them, and log files inside the container aren't needed.

Resource limits are set by the orchestrator. By default Tokio creates as many worker threads as the cores the process sees; with a hard CPU limit on the container, set the number of threads explicitly with `#[tokio::main(worker_threads = N)]` or the `TOKIO_WORKER_THREADS` variable.

## Common mistakes

Copying the whole project before building dependencies. Every code change rebuilds everything, and building the image takes tens of minutes.

Putting a debug build into the image. It's several times slower and larger; use `--release`.

Not handling `SIGTERM`. Every deployment cuts off active requests, and clients get errors.

## Exercises

1. Build an image of the service from the axum lesson with the Dockerfile from this lesson and compare its size with an image based on `rust:1.92`.
2. Change one line in `src/main.rs` and rebuild the image. Check in Docker's output that the dependency layer came from the cache.
3. Add a `GET /ready` that checks the database connection pool, plus `SIGTERM` handling. Run the container and stop it with `docker stop` while watching the log.

## Sources

- [cargo-chef](https://github.com/LukeMathWalker/cargo-chef)
- [Docker: Multi-stage builds](https://docs.docker.com/build/building/multi-stage/)
- [Distroless container images](https://github.com/GoogleContainerTools/distroless)
- [Kubernetes: Configure Liveness, Readiness and Startup Probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)
- [axum: graceful shutdown example](https://github.com/tokio-rs/axum/tree/main/examples/graceful-shutdown)
