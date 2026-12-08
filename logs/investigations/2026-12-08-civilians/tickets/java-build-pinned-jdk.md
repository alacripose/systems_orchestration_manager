Discovery CIV-2026-12-08-04 — parent contract: Civilians development and conformity (accepted 2026-12-08).

## What was found

`gradle.properties` pins two absolute JDK paths:

```
org.gradle.java.home=C:\\Program Files\\Eclipse Adoptium\\jdk-21.0.10.7-hotspot
server_java_home=C:\\Program Files\\Eclipse Adoptium\\jdk-25.0.4.7-hotspot
```

On 2026-12-08 neither path exists: `C:\Program Files\Eclipse Adoptium\` holds only
`jre-27.0.1.0-hotspot`, `javac` is not on `PATH`, `~/.gradle/jdks` holds no toolchain JDK, and
`C:\Users\ala\.jdks` does not exist. `./gradlew test --offline` therefore fails before compiling:

```
Value 'C:\Program Files\Eclipse Adoptium\jdk-21.0.10.7-hotspot' given for
org.gradle.java.home Gradle property is invalid (Java home supplied is invalid)
```

## Why it is a defect, not an environment accident

The comment above the pin explains the history — a JDK 25 `JAVA_HOME` broke the Groovy compiler with
"Unsupported class file major version 69" — and the pin was the workaround. A machine-specific absolute path
is the wrong form for that workaround: it makes the repository unbuildable on any machine but the one that
wrote it, and the failure is a Gradle property error that reads as "the project is broken" rather than
"install JDK 21". This is the same class of failure the family keeps hitting: a project that works for its
author and fails for the next person, with the requirement living in a comment instead of a check.

## Corrective action

1. Remove both absolute pins from the tracked `gradle.properties`; keep the *requirement* (build JDK 21,
   server JDK 25 for the 1.20.1 run) as data, e.g. a `jdk` section plus a small `tools/check-jdk` that fails
   with "install Temurin 21" instead of a property error.
2. Allow a local, untracked override (`gradle-local.properties`, gitignored) for the paths on a given
   machine, so the repository stays portable.
3. Add a build-time check that the toolchain major version is the expected one, and a test that the build
   refuses a wrong JDK with the actionable message.

## Verification required

`./gradlew test` green on a machine with only the documented JDK installed, plus one run proving the
actionable error when the JDK is absent. Not attempted here: no JDK exists on this machine, and installing
one is a system-level change the owner has not authorized.
