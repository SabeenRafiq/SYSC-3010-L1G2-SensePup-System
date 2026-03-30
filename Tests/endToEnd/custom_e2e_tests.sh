#!/bin/bash

# Run all masterpi tests

LOG_FILE="logs/masterpi_test_log.txt"

### Import helper functions
source "helpers.sh"

### Clear log file
if [ ! -d "logs" ]; then
    mkdir logs
else
    echo "" > $LOG_FILE
fi

### Start running tests
echo "Starting MasterPi End-to-End Tests..." >> $LOG_FILE


# run_test_sleep "Test4" "haptics_test.py" "masterpi_test.py"
# run_test_sleep "Test7" "haptics_test.py" "input.py"
# run_test_sleep "Test9" "masterpi_test.py" "input.py"
run_test_sleep "Test12" "masterpi_test.py" "input.py"
# run_test_sleep "Test13" "masterpi_test.py" "input.py"

echo "Report"
grep "FAILED" $LOG_FILE && echo "Some tests failed. Check the log file for details." || echo "All tests passed successfully!"
