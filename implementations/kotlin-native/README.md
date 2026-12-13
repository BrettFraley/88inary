# Kotlin/Native VM

This is the native-compiled implementation target for the 88inary VM.

Kotlin/Native compiles this VM implementation to a native executable using its LLVM-based backend. The 88inary program remains dynamic input interpreted by the VM; this is not a compiler that turns each 88inary program into a separate native binary.

## Build

Requires a compatible JDK. The Gradle wrapper is not included in this initial scaffold; use an installed Gradle version or generate a wrapper with `gradle wrapper`.

```bash
gradle tasks
```

Inspect the available tasks for the native Linux target. The exact task name can vary with Gradle and Kotlin plugin versions.
