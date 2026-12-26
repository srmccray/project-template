Feature: Human and Agent Diataxis Docs and Automated Drift Gates

  Scenario: Every runtime setting, HTTP route, and CLI flag is documented without drift
    Given the Settings model, FastAPI app routes, and CLI parsers
    When the documentation drift tests execute
    Then every Settings env var, HTTP route, and CLI flag appears in inline code in the reference docs and build-docs succeeds across all four Diataxis quadrants

  Scenario: Initialized services inherit complete Diataxis and agent operating documentation
    Given a repository initialized via scripts/init_project.py
    When platform-ci invariants and pytest run inside the initialized copy
    Then README.md, docs/index.md, and all four Diataxis quadrants compile with zero broken links and pass all documentation drift checks
