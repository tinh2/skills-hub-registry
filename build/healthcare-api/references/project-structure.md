# Healthcare API: FHIR project structure

Generate the FHIR-specific project structure:

```
project-name/
  src/
    config/
      env.ts                           # Environment validation
      database.ts                      # Database connection
      fhir.ts                          # FHIR server configuration
      auth.ts                          # SMART on FHIR configuration
      logger.ts                        # Structured audit logger
    fhir/
      capability-statement.ts          # CapabilityStatement resource
      fhir-router.ts                   # FHIR RESTful route handler
      bundle-processor.ts              # Transaction/batch Bundle processing
      search/
        search-parser.ts               # FHIR search parameter parser
        search-builder.ts              # Database query builder from FHIR search
        search-params/
          common.ts                    # _id, _lastUpdated, _tag, _profile
          patient.ts                   # Patient-specific search params
          observation.ts               # Observation-specific search params
          [resource].ts                # Per-resource search params
      validators/
        resource-validator.ts          # FHIR resource structure validation
        profile-validator.ts           # US Core profile validation
    resources/
      [resource]/
        model.ts                       # Database model (Prisma)
        fhir-mapping.ts                # DB model <-> FHIR resource mapping
        repository.ts                  # Database operations
        service.ts                     # Business logic + validation
        controller.ts                  # FHIR interaction handlers
        routes.ts                      # Route definitions
        search-params.ts               # Supported search parameters
        types.ts                       # TypeScript types
    shared/
      middleware/
        smart-auth.middleware.ts       # SMART on FHIR token validation
        scope-check.middleware.ts      # FHIR scope enforcement
        audit-logger.middleware.ts     # PHI access audit logging
        fhir-error-handler.ts         # OperationOutcome error responses
        request-context.ts             # Request ID, user context
        content-negotiation.ts         # Accept header handling (JSON/XML)
      types/
        fhir-types.ts                  # Core FHIR data types
        fhir-resources.ts              # Resource type definitions
        operation-outcome.ts           # OperationOutcome builder
        bundle.ts                      # Bundle type definitions
      utils/
        fhir-id.ts                     # FHIR-compliant ID generation
        fhir-instant.ts                # FHIR instant/dateTime formatting
        fhir-reference.ts              # Reference builder
        pagination.ts                  # FHIR Bundle pagination (next/prev links)
        phi-sanitizer.ts               # Strip PHI from error messages and logs
    audit/
      audit-event.model.ts             # AuditEvent FHIR resource model
      audit-event.service.ts           # Audit logging service
      audit-event.repository.ts        # Audit storage (append-only)
    prisma/
      schema.prisma                    # Database schema
      migrations/
      seed.ts                          # Synthetic test data (NO real PHI)
    app.ts                             # Application setup
    server.ts                          # Entry point with graceful shutdown
  tests/
    unit/
      resources/[resource]/
        service.test.ts
        fhir-mapping.test.ts
    integration/
      fhir/
        [resource].test.ts             # FHIR interaction tests
        search.test.ts                 # Search parameter tests
        bundle.test.ts                 # Transaction Bundle tests
        capability.test.ts             # CapabilityStatement tests
    helpers/
      setup.ts
      fhir-test-utils.ts              # FHIR resource factories for tests
      synthetic-data.ts               # Synthetic PHI for testing
  docker-compose.yml
  Dockerfile
  .env.example
  tsconfig.json
  package.json
```
