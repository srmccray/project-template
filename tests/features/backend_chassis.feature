Feature: Backend Chassis, Identity BFF, Alembic, and CI/CD Workflows

  Scenario: Health probe reports readiness without waking the DB unless check_db=true
    Given the FastAPI app created by "create_app"
    When a client requests "GET /healthz" without "check_db=true" and with "check_db=true"
    Then "/healthz" returns 200 without querying the database and "/healthz?check_db=true" reports db="ok"

  Scenario: Stateless Cookie BFF enforces owner-private, public-with-owner, and multi-user modes
    Given an offline "LocalIssuer" and apps configured in "owner-private", "public-with-owner", and "multi-user" modes
    When users complete OIDC PKCE login or call "/api/v1/session-info"
    Then "owner-private" mints the edge site cookie and rejects non-owners with 403
    And "multi-user" admits any valid authenticated principal without minting an edge site cookie
