# Coding principles

These apply to every language.

## SOLID

- **Single responsibility:** a class has one reason to change. Keep parsing, calculation, formatting and I/O separate.
- **Open/closed:** add a new variant (input format, output format, pricing rule) by adding a class, not by extending a `switch` or `if` chain in existing ones.
- **Liskov substitution:** every implementation honours the full contract of its abstraction: no "not supported" methods, no stricter inputs, no surprising results. Callers never check the concrete type. Prefer composition to inheritance.
- **Interface segregation:** interfaces are small and shaped by what the caller needs. No client depends on methods it does not use.
- **Dependency inversion:** business logic depends on abstractions it owns, never on files, console, network or clock directly. Pass dependencies in from outside and wire them up in one place, at the program's entry point.

Apply these where they solve a real problem: add an abstraction at an I/O boundary, or when there are several implementations or a variation the task calls for. Not one interface per class.

## Modules

- Group code by responsibility. Dependencies point towards the business logic and are never circular.
- Expose only what other modules need.

## Tests

- Write a failing test first; never change a test just to make it pass.
- Test observable behaviour, not internal details.
- Run all tests after every change to code, tests or build settings, before saying the work is done. Never commit such a change while a test fails, unless the user asks for it.
- Skip the tests when only documentation, instructions or the prompt log changed.

## Errors

- Report expected bad input as a result, not an exception.
- Never swallow an error silently.
