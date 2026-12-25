Feature: Non-Interactive Agent Initializer and Local Developer Sandbox

  Scenario: init_project.py rewrites identifiers, resets PMaC state, and passes invariants across auth/db modes
    Given a fresh copy of the template repository
    When an agent runs "scripts/init_project.py --name habit-tracker --auth owner-private --db postgres --json" or "--auth multi-user --db none --json"
    Then service names, stacks, OIDC manifests, and PMaC registries are updated cleanly with foundational ADRs preserved
    And the initialized repository passes "platform-ci invariants --all", "specops-guard --check-graph", "export_openapi.py --check", and "pytest"

  Scenario: dev.py doctor reports local toolchain readiness in JSON
    Given the repository scripts under "scripts/"
    When a developer runs "scripts/dev.py doctor --json"
    Then structured JSON readiness checks for Python, Node, and Docker are printed
