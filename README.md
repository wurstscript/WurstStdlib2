[![Build](https://github.com/wurstscript/WurstStdlib2/actions/workflows/build.yml/badge.svg?branch=pre1.24)](https://github.com/wurstscript/WurstStdlib2/actions/workflows/build.yml?query=branch%3Apre1.24)

# Wurst Standard Library

This branch targets Warcraft III patches before 1.24. The library provides collections, math and string utilities, Warcraft III native wrappers and object editing tools.

## Check the library

Use the latest stable Wurst compiler. From the repository root, run these commands to install the core Jass files for `v1.23a`, check the source and run the unit tests.

```sh
grill install
grill typecheck --quiet
grill test --quiet
```

## Linked lists

Use `LinkedListModule` when you need to iterate over every instance of a class. It links instances as they are constructed.

```wurst
class Item
    use LinkedListModule
```

For an ordinary `LinkedList`, use `for item in items`. In a loop that cannot reenter iteration on the same list, you can reuse the list's iterator with `for item from items.staticItr()`. A second call to `staticItr()` resets the first traversal.
