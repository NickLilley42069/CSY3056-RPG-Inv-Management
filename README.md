This scaffold is only a technical starting point. The placeholder component and test are not sufficient for a strong submission. You must adapt the scaffold to your own chosen software system, implement a meaningful Python component, write relevant tests, and explain how your CI/CD and Docker evidence supports reliable delivery.

You may modify or reorganise the structure where appropriate, provided your final submission still meets the assessment requirements and clearly demonstrates the required Python implementation, automated testing, CI/CD pipeline, Dockerfile, and supporting evidence.


##NOTE TO SELF;
to do basic terminal python test, use;
    py -m pytest -v

When code/tests change, need to rebuild my image using;
    docker build -t rpg-inventory .


NOTE;
    The system is default to run inventory.db but these tests run on test_inventory.db so if tests fail, the fix is to enter in the terminal;
    $env:DATABASE_NAME = "test_inventory.db"

    to run all tests;
    uv run python -m pytest -v

    if the tests fail, it is likely that the database being accessed is the inventory.db and not the test_inventory

##Database 