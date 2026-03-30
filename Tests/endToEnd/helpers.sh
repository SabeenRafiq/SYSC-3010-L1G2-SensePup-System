#!/bin/bash

### Helper functions
# Inputs: test directory, python test script, python input script
run_test() {
    TEST_DIR=$1
    echo "Running $TEST_DIR..." | tee -a $LOG_FILE
    cd $TEST_DIR
    python3 ./$2 | tee -a ../$LOG_FILE &
    PID1=$!
    python3 ./$3 | tee -a ../$LOG_FILE &
    PID2=$!
    wait $PID1 $PID2
    echo "$TEST_DIR complete" | tee -a ../$LOG_FILE
    cd ..
}

run_test_sleep() {
    run_test $1 $2 $3
    sleep 5
}