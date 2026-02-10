set dotenv-filename := ".env.just"

python_interpreter := trim(env("PYTHON_INTERPRETER", ""))
die := if python_interpreter == "" {
    error("No PYTHON_INTERPRETER has been set. Did you forgot to set it in your environment?")
} else {
    "no"
}

JUST_DIRECTORY := justfile_directory()
COVERAGE_REPORT_PATH := join( JUST_DIRECTORY, "htmlcov")
TEST_DIRECTORY := join( JUST_DIRECTORY, "tests")


default:
    @just --list

# Display global information about the project
info:
    @echo "\033[1mProject ${PROJECT_NAME} \033[0m"
    @if [ -z {{python_interpreter}} ]; then \
      echo "\033[33mNo specific interpreter used\033[0m"; \
    else \
      echo "\033[34mFrom interpreter\033[0m: \033[32m{{python_interpreter}}\033[0m"; \
    fi
    @poetry env info
    @echo

# Prepare the whole project for development
setup: install
    @echo
    @echo "Setup completed"

# Create a new virtual environment and Install your project's dependencies in it. Possible values for level: dev | prod
install level="dev":
    @if [ "{{ level }}" != "dev" -a "{{ level }}" != "prod" ]; then \
      echo "Invalid value given for parameter 'level'."; \
      echo "Got '{{ level }}', expected 'dev' or 'prod'."; \
      false; \
    fi
    @if [ "${PYTHON_INTERPRETER:=""}" != "" ]; then poetry env use ${PYTHON_INTERPRETER}; fi
    @poetry install --all-extras {{ if level == "prod" { "--only-root" } else { "--with dev" } }}

# Remove all generated files such as builds, coverage reports, mypy caches ...
clean:
    @find {{JUST_DIRECTORY}} -type d -name ".pytest_cache" -exec rm -rf {} \; 2>/dev/null || true
    @find {{JUST_DIRECTORY}} -type d -name ".mypy_cache" -exec rm -rf {} \; 2>/dev/null || true
    @find {{JUST_DIRECTORY}} -name "__pycache__" -exec rm -rf {} \; 2>/dev/null || true
    @find {{JUST_DIRECTORY}} -name ".ruff_cache" -exec rm -rf {} \; 2>/dev/null || true
    @find {{JUST_DIRECTORY}} -name ".DS_Store" -exec rm -rf {} \; 2>/dev/null || true
    @for suffix in "pyc pyo"; do find {{JUST_DIRECTORY}} -name "*.${suffix}" -exec rm -f {} \; 2>/dev/null || true ; done
    @rm -rf {{COVERAGE_REPORT_PATH}} || true
    @rm -rf .coverage || true

# Shutdown the environment. By default, do not remove the environment. Possible values for method: keep | remove
teardown method="keep":
    @if [ "{{ method }}" != "keep" -a "{{ method }}" != "remove" ]; then \
      echo "Invalid value given for parameter 'method'."; \
      echo "Got '{{ method }}', expected 'keep' or 'remove'."; \
      false; \
    fi
    @if [ "{{ method }}" == "remove" ]; then rm -rf $(poetry env info -p); fi

# Find a string in python files
findpy PATTERN:
    @echo Searching for pattern [{{ PATTERN }}] in Python files
    @find . -name "*.py" | xargs grep --color {{ PATTERN }}

# Run formatter and fix safe issues.
format:
    @poetry run ruff format ${PROJECT_DIRS} --preview

# Check that your code is correctly formatted (it won't fix it!)
format-check:
    @poetry run ruff format --check ${PROJECT_DIRS} --preview

parse some_file:
    @poetry run todo {{ some_file }}

start-client:
    @cd {{ JUST_DIRECTORY }}/src/client && python main.py