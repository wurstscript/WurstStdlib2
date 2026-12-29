![Wurst Standard Library](https://i.imgur.com/L3xfAs4.png)

[![Build](https://github.com/wurstscript/WurstStdlib2/actions/workflows/build.yml/badge.svg?branch=master)](https://github.com/wurstscript/WurstStdlib2/actions/workflows/build.yml?query=branch%3Amaster)

# Wurst Standard Library

This branch targets Warcraft III 3.0 and later. The library provides collections, math and string utilities, Warcraft III native wrappers and object editing tools.

## Choose a collection

* Use `ArrayList<T:>` for indexed access and appending. Use `IntMap<V:>` for integer keys. Both specialize storage for the element or value type.
* Use `LinkedList<T>` for frequent changes at either end or removal through an iterator. `HashList<T>` tracks duplicate counts and `HashSet<T>` keeps elements unique.

The colon belongs in a generic declaration. At the call site, write `new ArrayList<real>()` or `new IntMap<string>()`. Destroy collections when finished and manage the lifetime of any objects you store in them.

## Check the library

Use the latest stable Wurst compiler. From the repository root, run these commands to install the core Jass files for `v3.0`, check the source and run the unit tests.

```sh
grill install
grill typecheck --quiet
grill test --quiet
```

See the [library documentation](https://wurstlang.org/stdlib) and [contribution guide](CONTRIBUTING.md).
For in-game regression checks, see the [runtime test guide](tests/README.md).
