name: Bug report
description: Report something that is broken or not working as expected.
title: "[BUG] "
labels:
  - bug

body:
  - type: markdown
    attributes:
      value: |
        Thanks for taking the time to report a bug!

        Please provide as much detail as possible so we can understand and reproduce the issue. If you're unsure about something, just say so.

  - type: textarea
    id: description
    attributes:
      label: Describe the bug
      description: What went wrong? Include any unexpected behaviour you observed.
      placeholder: A clear and concise description of the issue.
    validations:
      required: true

  - type: textarea
    id: reproduction
    attributes:
      label: Steps to reproduce
      description: Walk us through the steps needed to trigger the issue.
      placeholder: |
        1. Open...
        2. Upload...
        3. Select...
        4. Observe...
    validations:
      required: true

  - type: textarea
    id: expected
    attributes:
      label: Expected behaviour
      description: What did you expect to happen?
      placeholder: Describe the expected outcome.
    validations:
      required: true

  - type: textarea
    id: actual
    attributes:
      label: Actual behaviour
      description: What happened instead?
      placeholder: Describe what actually happened.
    validations:
      required: true

  - type: dropdown
    id: environment
    attributes:
      label: Where did you encounter this issue?
      options:
        - Local installation
        - Deployed Streamlit application
        - Jupyter notebook
        - Other
    validations:
      required: true

  - type: input
    id: operating_system
    attributes:
      label: Operating system
      placeholder: Windows 11, Ubuntu 24.04, macOS, etc.
    validations:
      required: false

  - type: input
    id: python_version
    attributes:
      label: Python version
      placeholder: e.g. 3.11.9
    validations:
      required: false

  - type: textarea
    id: logs
    attributes:
      label: Error messages or logs
      description: Paste relevant error messages. Please remove any private information before submitting.
      placeholder: Paste the relevant traceback or error output here.
    validations:
      required: false

  - type: upload
    id: attachments
    attributes:
      label: Screenshots and attachments
      description: Upload screenshots or other files that help demonstrate the issue.
    validations:
      required: false

  - type: textarea
    id: additional_context
    attributes:
      label: Additional context
      description: Anything else that might help us understand or reproduce the issue?
    validations:
      required: false
