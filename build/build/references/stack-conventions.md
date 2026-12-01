# Stack Conventions (per framework)

**Backend — Node.js (Fastify):**
- TypeScript strict mode, Fastify 5, Prisma, Zod validation
- Pino logging (built into Fastify), Vitest for tests
- @fastify/jwt, @fastify/swagger, @fastify/cors
- Module structure: `src/modules/[feature]/{controller,service,repository,routes,schema,types}.ts`
- Shared: `src/shared/{middleware,plugins,utils,types}/`
- Config: `src/config/{env,database,auth,logger}.ts`

**Backend — Node.js (Express):**
- TypeScript strict mode, Express 5, Prisma, Zod or Joi validation
- Winston or Pino logging, Jest or Vitest for tests
- Module structure: `src/modules/[feature]/{controller,service,repository,routes,validation}.ts`
- Middleware: `src/middleware/{auth,error-handler,validation}.ts`

**Backend — Node.js (NestJS):**
- TypeScript strict mode, NestJS with decorators, Prisma or TypeORM
- Built-in validation pipes (class-validator), Swagger via @nestjs/swagger
- Module structure: `src/[feature]/{feature.module,controller,service,entity,dto}.ts`
- Guards for auth, interceptors for response transformation

**Backend — Python (FastAPI):**
- Python 3.11+, Pydantic for validation, SQLAlchemy or Prisma-Python
- Alembic for migrations, pytest for tests, uvicorn for serving
- Module structure: `app/[feature]/{router,service,repository,schemas,models}.py`
- Shared: `app/core/{config,database,security,dependencies}.py`

**Backend — Python (Django):**
- Python 3.11+, Django REST Framework, Django ORM
- Built-in migrations, pytest-django for tests
- App structure: `apps/[feature]/{models,views,serializers,urls,tests}.py`

**Backend — Go:**
- Go 1.21+, Chi or Gin router, GORM or sqlx
- Module structure: `internal/[feature]/{handler,service,repository,models}.go`
- Shared: `internal/{middleware,config,database}/`
- `cmd/server/main.go` entry point

**Backend — Rails:**
- Ruby 3.2+, Rails 7+ API mode, ActiveRecord
- Standard Rails structure: `app/{controllers,models,services,serializers}/`
- RSpec for tests, Rubocop for linting
