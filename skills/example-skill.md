---
id: python-error-handling
title: Python error handling conventions
tags: [python, errors, exceptions]
triggers: [exception, try, catch, error handling, raise]
created: 2025-01-10
updated: 2025-01-10
dependencies: [python-project-structure]
---

When writing Python, always use specific exception types, never bare `except:`.
Log errors with context using `logging.exception()`, not `print()`.
Custom exceptions should inherit from a project-level `AppError` base class.
Re-raise with `raise ... from err` to preserve traceback chain.
