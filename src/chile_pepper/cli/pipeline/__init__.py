"""One class per part of the analyze pipeline: Preprocessing, then one per objective.

Each runs its calculations in order, says what each did, saves what it produces through an OutputSaver, and returns
its result for the parts after it.
"""
