#!/bin/bash
# I clearly didn't do this .sh at all, it is completely gpt generated, and I am not a 
# ashamed of that... I know how to do everything in this file, just lazy 😃

# Test runner script for vulnerabilidad project
# Activates virtual environment and sets proper Python path

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}Vulnerabilidad Project Test Runner${NC}"
echo -e "${BLUE}=================================${NC}"

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo -e "${RED}Error: Virtual environment not found. Please create .venv first.${NC}"
    exit 1
fi

echo -e "${YELLOW}Activating virtual environment...${NC}"
# Activate virtual environment
source .venv/bin/activate

# Set Python path to include src and tests directories
export PYTHONPATH=./src:./tests

# List of available tests (only those that can be executed)
declare -a tests=(
    "numerical_testing"
    "convergence_testing"
)

# Function to run a single test
run_test() {
    local test_name=$1
    echo -e "\n${YELLOW}========================================${NC}"
    echo -e "${YELLOW}Running: $test_name${NC}"
    echo -e "${YELLOW}========================================${NC}"
    
    python3 -m tests."$test_name"
    local exit_code=$?
    
    if [ $exit_code -eq 0 ]; then
        echo -e "\n${GREEN}✓ $test_name completed successfully${NC}"
    else
        echo -e "\n${RED}✗ $test_name failed (exit code: $exit_code)${NC}"
    fi
    
    return $exit_code
}

# Main execution
if [ $# -eq 0 ]; then
    # Run all tests if no arguments provided
    echo -e "${YELLOW}Running all available tests...${NC}"
    
    failed_tests=()
    total_tests=${#tests[@]}
    completed_tests=0
    
    for test in "${tests[@]}"; do
        if run_test "$test"; then
            ((completed_tests++))
        else
            failed_tests+=("$test")
        fi
    done
    
    echo -e "\n${BLUE}========================================${NC}"
    echo -e "${BLUE}Test Summary${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo -e "${YELLOW}Total tests: $total_tests${NC}"
    echo -e "${GREEN}Completed: $completed_tests${NC}"
    echo -e "${RED}Failed: ${#failed_tests[@]}${NC}"
    
    if [ ${#failed_tests[@]} -eq 0 ]; then
        echo -e "\n${GREEN}🎉 All tests completed successfully!${NC}"
        exit 0
    else
        echo -e "\n${RED}Failed tests:${NC}"
        for test in "${failed_tests[@]}"; do
            echo -e "${RED}  - $test${NC}"
        done
        exit 1
    fi
    
elif [ "$1" = "--list" ]; then
    # List available tests
    echo -e "${YELLOW}Available tests:${NC}"
    for test in "${tests[@]}"; do
        echo -e "  ${GREEN}- $test${NC}"
    done
    echo -e "\n${BLUE}Note: utils_testing.py doesn't have a main function and is excluded${NC}"
    
elif [ "$1" = "--help" ] || [ "$1" = "-h" ]; then
    # Show help
    echo -e "${YELLOW}Usage: $0 [TEST_NAME|--list|--help]${NC}"
    echo ""
    echo -e "${YELLOW}Options:${NC}"
    echo -e "  ${GREEN}(no args)${NC}     Run all tests"
    echo -e "  ${GREEN}TEST_NAME${NC}     Run specific test"
    echo -e "  ${GREEN}--list${NC}        List available tests"
    echo -e "  ${GREEN}--help, -h${NC}    Show this help"
    echo ""
    echo -e "${YELLOW}Examples:${NC}"
    echo -e "  ${BLUE}$0${NC}                           # Run all tests"
    echo -e "  ${BLUE}$0 numerical_testing${NC}         # Run only numerical_testing"
    echo -e "  ${BLUE}$0 convergence_testing${NC}       # Run only convergence_testing"
    
else
    # Run specific test
    test_name="$1"
    
    # Check if test exists in our list
    if [[ " ${tests[@]} " =~ " ${test_name} " ]]; then
        run_test "$test_name"
        exit $?
    else
        echo -e "${RED}Error: Test '$test_name' not found.${NC}"
        echo -e "${YELLOW}Available tests:${NC}"
        for test in "${tests[@]}"; do
            echo -e "  ${GREEN}- $test${NC}"
        done
        exit 1
    fi
fi
