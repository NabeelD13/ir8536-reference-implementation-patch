# Testing

## Plan

To test the execution of the software we will install and
run the examples in the various README files found in the
[`code`](code) and [`examples`](examples) directories.

Follow the instructions and ensure that the output matches
the output in the README files.

Below are the detailed steps to take, taken from the various
README files:

### Instructions

- Install the backend software according to the instructions in the
  [`code/README.md`](code/README.md) file.

- Launch the three-ecosystem example according to the instructions in the
  [`examples/README.md`](examples/README.md) file.

- Following the instructions in the
  [`examples/dashboard/README.md`](examples/dashboard/README.md) file:

    - Install the web dashboard.

    - Launch the web dashboard.

    - Add the three ecosystems to the dashboard.

    - Navigate to the  `Populate Records` page.

    - Click the `Populate Manufacturing Value Chain Example` button.

    - Verify that the records are injected correctly and that
      the directed graph is visually displayed at the bottom,
      just as indicated in the
      [`examples/dashboard/README.md`](examples/dashboard/README.md) file.

## Execution

We followed the instructions above to install the backend
code, launch the three-ecosystem examples, and run the
web dashboard.

### Results

Everything worked as expected and passed.

### Platforms Tested

These tests were conducted on the following platforms and Python versions:

- MacOS Sequoia (Apple Silicon), Python versions 3.9 and 3.13
- Linux (RedHat 7.9), Python versions 3.6 and 3.9
- Linux (Ubuntu 22.04), Python versions 3.9 and 3.13
- Windows 11, Python version 3.12

| Platform                   | v3.6 | v3.9 | v3.12 | v3.13 |
|----------------------------|:----:|:----:|:-----:|:-----:|
| MacOS 15.6 (Apple Silicon) |      |  ✓   |       |   ✓   |
| Linux (RHEL 7.9)           |  ✓   |  ✓   |       |       |
| Linux (Ubuntu 22.04)       |      |  ✓   |       |   ✓   |
| Windows 11                 |      |      |   ✓   |       |
