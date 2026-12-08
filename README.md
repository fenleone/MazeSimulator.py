## Technical Implementation & References
To build an interactive, non-blocking GUI in Python, this project combines core data structures (`list`, `collections.deque`, `set`, `dict`) with event driven GUI patterns:
- **Object-Oriented Design:** Encapsulated the grid state, UI widgets, and Q-table inside `MazeLearningSimulator` ([Python Classes Documentation](https://docs.python.org/3/tutorial/classes.html)).
- **Frame-by-Frame Animation:** Used Tkinter's event loop and `.after()` scheduling to animate search steps and wall growth without freezing the interface ([Tkinter Documentation](https://docs.python.org/3/library/tkinter.html)).
- **Closure State Management:** Used nested `step()` functions with the `nonlocal` keyword to track step counts across animation frames ([Real Python `nonlocal` Guide](https://realpython.com/ref/keywords/nonlocal/)).
