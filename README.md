[![Build](https://github.com/wurstscript/WurstStdlib2/actions/workflows/build.yml/badge.svg?branch=pre1.29)](https://github.com/wurstscript/WurstStdlib2/actions/workflows/build.yml?query=branch%3Apre1.29)

# Wurst Standard Library

This branch targets Warcraft III 1.24 through 1.31. The library provides collections, math and string utilities, Warcraft III native wrappers and object editing tools.

## Check the library

Use the latest stable Wurst compiler. From the repository root, run these commands to install the core Jass files for `v1.28`, check the source and run the unit tests.

```sh
grill install
grill typecheck --quiet
grill test --quiet
```

## Array lists and integer maps

Use `ArrayList<T:>` for indexed access and appends. Use `IntMap<V:>` for integer keys. Both store values directly, including tuples and handles. The map uses a native hashtable only for the index of each key.

```wurst
package Scores
import ArrayList
import IntMap

init
    let scores = new ArrayList<int>(3)
    scores.add(10, 20, 30)
    let byLevel = new IntMap<int>()
    for i = 0 to scores.size() - 1
        byLevel.put(i + 1, scores[i])
    print(byLevel.get(2)) // 20
    destroy byLevel
    destroy scores
```

On Jass, lists of the same element type share `JASS_MAX_ARRAY_SIZE` slots. An `IntMap<int>` uses two integer lists for its keys and values. Reserve capacity when you know the list size and destroy collections you own when finished.

## Linked lists

Use `LinkedListModule` when you need to iterate over every instance of a class. It links instances as they are constructed.

```wurst
class Item
    use LinkedListModule
```

For an ordinary `LinkedList`, use `for value in items`. In a loop that cannot reenter iteration on the same list, you can reuse the list's iterator with `for value from items.staticItr()`. A second call to `staticItr()` resets the first traversal.
