Feature: Platform-CDK Serverless Stack and Minimal WCAG AA Web Shell

  Scenario: ServiceStack synthesizes standard outputs with opt-in viewerGate and firstDeploy asset mode
    Given "infra/" composed from SHA-pinned "@srmccray/platform-cdk"
    When CDK synthesizes "ProjectTemplateStack" with "enableViewerGate" true and false
    Then all standard outputs and ARM64 container Lambda properties are emitted
    And "SiteKeyValueStoreArn" is emitted if and only if "enableViewerGate" is enabled

  Scenario: Minimal web shell checks session state and exposes deterministic OpenAPI contract
    Given "scripts/export_openapi.py" and the React/Vite app under "web/"
    When "export_openapi.py --check" and frontend unit/E2E checks run
    Then "web/openapi.json" matches the FastAPI schema and the shell passes WCAG 2.1 AA checks
