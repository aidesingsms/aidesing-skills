---
name: senior-dev
description: "Senior Software Developer - Arquitectura, código limpio, patrones de diseño, revisión de código, testing, DevOps. Use when: diseñar sistemas, refactorizar código, code review, debugging complejo, optimización de performance, decisiones arquitectónicas."
homepage: https://github.com/openclaw/openclaw
metadata: { "openclaw": { "emoji": "👨‍💻", "requires": { "bins": ["git", "node", "python3"] } } }
---

# Senior Developer Skill

Arquitectura de software, código limpio, patrones de diseño y mejores prácticas de desarrollo.

## When to Use

✅ **USE this skill when:**

- Diseñar arquitectura de sistemas
- Refactorizar código legacy
- Code review y análisis de calidad
- Debugging de problemas complejos
- Optimización de performance
- Elegir tecnologías y stacks
- Diseñar APIs y contratos
- Implementar testing estratégico
- Configurar CI/CD pipelines
- Documentar decisiones arquitectónicas (ADRs)

## When NOT to Use

❌ **DON'T use this skill when:**

- Tareas simples de scripting → use bash/python directamente
- Configuración básica de herramientas → use docs oficiales
- Problemas de sintaxis simples → use linter/IDE
- Deployment rutinario → use scripts existentes

## Principios SOLID

```typescript
// S - Single Responsibility
// ❌ Mal
class UserManager {
  createUser() {}
  sendEmail() {}
  logActivity() {}
  generateReport() {}
}

// ✅ Bien
class UserService {
  createUser() {}
}

class EmailService {
  sendEmail() {}
}

class Logger {
  logActivity() {}
}
```

```typescript
// O - Open/Closed
// ❌ Mal
class AreaCalculator {
  calculate(shape: string, width: number, height: number) {
    if (shape === 'rectangle') return width * height;
    if (shape === 'triangle') return (width * height) / 2;
  }
}

// ✅ Bien
interface Shape {
  area(): number;
}

class Rectangle implements Shape {
  constructor(private width: number, private height: number) {}
  area() { return this.width * this.height; }
}

class Triangle implements Shape {
  constructor(private base: number, private height: number) {}
  area() { return (this.base * this.height) / 2; }
}
```

## Patrones de Diseño

### Creacionales

```typescript
// Factory Pattern
interface DatabaseConnection {
  connect(): Promise<void>;
  query(sql: string): Promise<any[]>;
}

class PostgresConnection implements DatabaseConnection {
  async connect() { /* ... */ }
  async query(sql: string) { /* ... */ }
}

class MySQLConnection implements DatabaseConnection {
  async connect() { /* ... */ }
  async query(sql: string) { /* ... */ }
}

class DatabaseFactory {
  static create(type: 'postgres' | 'mysql'): DatabaseConnection {
    switch (type) {
      case 'postgres': return new PostgresConnection();
      case 'mysql': return new MySQLConnection();
      default: throw new Error(`Unknown database type: ${type}`);
    }
  }
}
```

```typescript
// Singleton (con lazy initialization y thread-safe)
class ConfigManager {
  private static instance: ConfigManager;
  private config: Map<string, any> = new Map();

  private constructor() {}

  static getInstance(): ConfigManager {
    if (!ConfigManager.instance) {
      ConfigManager.instance = new ConfigManager();
    }
    return ConfigManager.instance;
  }

  get(key: string): any {
    return this.config.get(key);
  }

  set(key: string, value: any): void {
    this.config.set(key, value);
  }
}
```

### Estructurales

```typescript
// Adapter Pattern
// Adaptar interfaz incompatible
interface ModernPaymentGateway {
  processPayment(amount: number, currency: string): Promise<string>;
}

class LegacyPaymentSystem {
  makePayment(amountInCents: number, currencyCode: string): string {
    return `payment_${Date.now()}`;
  }
}

class PaymentAdapter implements ModernPaymentGateway {
  constructor(private legacy: LegacyPaymentSystem) {}

  async processPayment(amount: number, currency: string): Promise<string> {
    const amountInCents = Math.round(amount * 100);
    return this.legacy.makePayment(amountInCents, currency);
  }
}
```

```typescript
// Decorator Pattern
interface Coffee {
  cost(): number;
  description(): string;
}

class SimpleCoffee implements Coffee {
  cost() { return 10; }
  description() { return 'Simple coffee'; }
}

abstract class CoffeeDecorator implements Coffee {
  constructor(protected coffee: Coffee) {}
  cost() { return this.coffee.cost(); }
  description() { return this.coffee.description(); }
}

class Milk extends CoffeeDecorator {
  cost() { return this.coffee.cost() + 2; }
  description() { return `${this.coffee.description()}, milk`; }
}

class Sugar extends CoffeeDecorator {
  cost() { return this.coffee.cost() + 1; }
  description() { return `${this.coffee.description()}, sugar`; }
}

// Uso
const coffee = new Sugar(new Milk(new SimpleCoffee()));
// cost: 13, description: "Simple coffee, milk, sugar"
```

### De Comportamiento

```typescript
// Strategy Pattern
interface SortStrategy {
  sort<T>(data: T[]): T[];
}

class QuickSort implements SortStrategy {
  sort<T>(data: T[]): T[] {
    if (data.length <= 1) return data;
    const pivot = data[Math.floor(data.length / 2)];
    const left = data.filter(x => x < pivot);
    const middle = data.filter(x => x === pivot);
    const right = data.filter(x => x > pivot);
    return [...this.sort(left), ...middle, ...this.sort(right)];
  }
}

class MergeSort implements SortStrategy {
  sort<T>(data: T[]): T[] {
    if (data.length <= 1) return data;
    const mid = Math.floor(data.length / 2);
    const left = this.sort(data.slice(0, mid));
    const right = this.sort(data.slice(mid));
    return this.merge(left, right);
  }

  private merge<T>(left: T[], right: T[]): T[] {
    const result: T[] = [];
    while (left.length && right.length) {
      result.push(left[0] <= right[0] ? left.shift()! : right.shift()!);
    }
    return [...result, ...left, ...right];
  }
}

class Sorter {
  constructor(private strategy: SortStrategy) {}

  setStrategy(strategy: SortStrategy) {
    this.strategy = strategy;
  }

  sort<T>(data: T[]): T[] {
    return this.strategy.sort(data);
  }
}
```

```typescript
// Observer Pattern
interface Observer {
  update(event: string, data: any): void;
}

interface Subject {
  attach(observer: Observer): void;
  detach(observer: Observer): void;
  notify(event: string, data: any): void;
}

class EventEmitter implements Subject {
  private observers: Observer[] = [];

  attach(observer: Observer): void {
    this.observers.push(observer);
  }

  detach(observer: Observer): void {
    const index = this.observers.indexOf(observer);
    if (index > -1) this.observers.splice(index, 1);
  }

  notify(event: string, data: any): void {
    this.observers.forEach(observer => observer.update(event, data));
  }
}

class Logger implements Observer {
  update(event: string, data: any): void {
    console.log(`[LOG] Event: ${event}, Data:`, data);
  }
}

class MetricsCollector implements Observer {
  update(event: string, data: any): void {
    // Enviar métricas a sistema externo
  }
}
```

## Arquitectura Limpia (Clean Architecture)

```
src/
├── domain/           # Entidades y reglas de negocio
│   ├── entities/
│   ├── repositories/
│   └── services/
├── application/      # Casos de uso
│   ├── usecases/
│   ├── dto/
│   └── interfaces/
├── infrastructure/   # Implementaciones concretas
│   ├── database/
│   ├── http/
│   └── external/
└── presentation/     # Interfaces de usuario
    ├── controllers/
    ├── views/
    └── middleware/
```

```typescript
// Domain - Entidad pura
class User {
  constructor(
    public readonly id: string,
    public readonly email: string,
    public readonly name: string
  ) {}

  validateEmail(): boolean {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(this.email);
  }
}

// Domain - Repository Interface
interface UserRepository {
  findById(id: string): Promise<User | null>;
  findByEmail(email: string): Promise<User | null>;
  save(user: User): Promise<void>;
  delete(id: string): Promise<void>;
}

// Application - Use Case
class CreateUserUseCase {
  constructor(private userRepository: UserRepository) {}

  async execute(input: CreateUserInput): Promise<CreateUserOutput> {
    const existingUser = await this.userRepository.findByEmail(input.email);
    if (existingUser) {
      throw new Error('User already exists');
    }

    const user = new User(
      generateId(),
      input.email,
      input.name
    );

    if (!user.validateEmail()) {
      throw new Error('Invalid email format');
    }

    await this.userRepository.save(user);

    return {
      id: user.id,
      email: user.email,
      name: user.name
    };
  }
}

// Infrastructure - Repository Implementation
class PostgresUserRepository implements UserRepository {
  constructor(private db: DatabaseConnection) {}

  async findById(id: string): Promise<User | null> {
    const result = await this.db.query(
      'SELECT * FROM users WHERE id = $1',
      [id]
    );
    if (result.length === 0) return null;
    return this.mapToUser(result[0]);
  }

  async findByEmail(email: string): Promise<User | null> {
    const result = await this.db.query(
      'SELECT * FROM users WHERE email = $1',
      [email]
    );
    if (result.length === 0) return null;
    return this.mapToUser(result[0]);
  }

  async save(user: User): Promise<void> {
    await this.db.query(
      `INSERT INTO users (id, email, name) 
       VALUES ($1, $2, $3)
       ON CONFLICT (id) DO UPDATE 
       SET email = $2, name = $3`,
      [user.id, user.email, user.name]
    );
  }

  async delete(id: string): Promise<void> {
    await this.db.query('DELETE FROM users WHERE id = $1', [id]);
  }

  private mapToUser(row: any): User {
    return new User(row.id, row.email, row.name);
  }
}
```

## Testing Estratégico

```typescript
// Unit Test con Jest
describe('CreateUserUseCase', () => {
  let useCase: CreateUserUseCase;
  let mockRepository: jest.Mocked<UserRepository>;

  beforeEach(() => {
    mockRepository = {
      findById: jest.fn(),
      findByEmail: jest.fn(),
      save: jest.fn(),
      delete: jest.fn()
    };
    useCase = new CreateUserUseCase(mockRepository);
  });

  it('should create a new user successfully', async () => {
    mockRepository.findByEmail.mockResolvedValue(null);
    mockRepository.save.mockResolvedValue(undefined);

    const result = await useCase.execute({
      email: 'test@example.com',
      name: 'Test User'
    });

    expect(result.email).toBe('test@example.com');
    expect(mockRepository.save).toHaveBeenCalled();
  });

  it('should throw error if user already exists', async () => {
    mockRepository.findByEmail.mockResolvedValue(
      new User('1', 'test@example.com', 'Existing')
    );

    await expect(useCase.execute({
      email: 'test@example.com',
      name: 'Test User'
    })).rejects.toThrow('User already exists');
  });
});
```

```typescript
// Integration Test
import { setupTestDatabase, teardownTestDatabase } from './test-helpers';

describe('UserRepository Integration', () => {
  let repository: PostgresUserRepository;
  let db: TestDatabase;

  beforeAll(async () => {
    db = await setupTestDatabase();
    repository = new PostgresUserRepository(db.connection);
  });

  afterAll(async () => {
    await teardownTestDatabase(db);
  });

  beforeEach(async () => {
    await db.cleanTable('users');
  });

  it('should persist and retrieve user', async () => {
    const user = new User('1', 'test@example.com', 'Test');
    
    await repository.save(user);
    const retrieved = await repository.findById('1');
    
    expect(retrieved).toEqual(user);
  });
});
```

## Code Review Checklist

### Antes de enviar PR

```bash
# 1. Lint y formateo
npm run lint
npm run format

# 2. Tests
npm run test
npm run test:integration

# 3. Type checking
npm run type-check

# 4. Build
npm run build

# 5. Verificar cobertura
npm run test:coverage
```

### Checklist Manual

- [ ] **Funcionalidad**: El código hace lo que debe hacer
- [ ] **Tests**: Hay tests unitarios y de integración
- [ ] **Edge cases**: Se manejan casos límite y errores
- [ ] **Nombres**: Variables, funciones y clases son descriptivas
- [ ] **Tamaño**: Funciones < 20 líneas, clases < 200 líneas
- [ ] **DRY**: No hay duplicación de código
- [ ] **Comentarios**: Solo cuando el código no se explica solo
- [ ] **Documentación**: APIs públicas están documentadas
- [ ] **Performance**: No hay queries N+1 ni algoritmos ineficientes
- [ ] **Seguridad**: No hay secrets hardcodeados, validación de inputs

## Debugging Avanzado

```bash
# Node.js profiling
node --prof app.js
node --prof-process isolate-0x*.log > profile.txt

# Memory heap snapshot
node --inspect app.js
# Chrome DevTools → Memory tab

# CPU profiling
node --cpu-prof app.js

# Trace events
node --trace-event-categories v8,node,http app.js
```

```typescript
// Structured logging
import { createLogger, format, transports } from 'winston';

const logger = createLogger({
  level: 'info',
  format: format.combine(
    format.timestamp(),
    format.errors({ stack: true }),
    format.json()
  ),
  defaultMeta: { service: 'user-service' },
  transports: [
    new transports.File({ filename: 'error.log', level: 'error' }),
    new transports.File({ filename: 'combined.log' }),
  ],
});

// Uso con contexto
logger.info('User created', {
  userId: user.id,
  email: user.email,
  timestamp: Date.now(),
  requestId: context.requestId
});
```

## Performance Optimization

```typescript
// Lazy loading
class HeavyService {
  private instance: ExpensiveResource | null = null;

  getResource(): ExpensiveResource {
    if (!this.instance) {
      this.instance = new ExpensiveResource();
    }
    return this.instance;
  }
}

// Caching con TTL
class Cache<T> {
  private store = new Map<string, { value: T; expiry: number }>();

  set(key: string, value: T, ttlMs: number): void {
    this.store.set(key, {
      value,
      expiry: Date.now() + ttlMs
    });
  }

  get(key: string): T | undefined {
    const item = this.store.get(key);
    if (!item) return undefined;
    if (Date.now() > item.expiry) {
      this.store.delete(key);
      return undefined;
    }
    return item.value;
  }
}

// Connection pooling
class DatabasePool {
  private connections: Connection[] = [];
  private maxConnections = 10;

  async acquire(): Promise<Connection> {
    const available = this.connections.find(c => !c.inUse);
    if (available) {
      available.inUse = true;
      return available;
    }
    if (this.connections.length < this.maxConnections) {
      const conn = await this.createConnection();
      conn.inUse = true;
      this.connections.push(conn);
      return conn;
    }
    throw new Error('Connection pool exhausted');
  }

  release(connection: Connection): void {
    connection.inUse = false;
  }
}
```

## CI/CD Pipeline (GitHub Actions)

```yaml
# .github/workflows/ci.yml
name: CI

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:14
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432

    steps:
    - uses: actions/checkout@v3
    
    - name: Setup Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'
        cache: 'npm'
    
    - name: Install dependencies
      run: npm ci
    
    - name: Lint
      run: npm run lint
    
    - name: Type check
      run: npm run type-check
    
    - name: Unit tests
      run: npm run test:unit
    
    - name: Integration tests
      run: npm run test:integration
      env:
        DATABASE_URL: postgres://postgres:postgres@localhost:5432/test
    
    - name: Build
      run: npm run build
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
```

## ADR Template (Architecture Decision Record)

```markdown
# ADR-001: Elección de Base de Datos

## Status
Accepted

## Context
Necesitamos persistencia para usuarios, sesiones y métricas.
Requerimientos:
- ACID compliance
- Escalabilidad horizontal
- JSON support
- Full-text search

## Decision
Usaremos PostgreSQL 14+ con:
- Read replicas para queries
- Partitioning para tablas grandes
- pgvector para embeddings

## Consequences
Positivas:
- Mature ecosystem
- JSONB para datos semi-estructurados
- Extensiones (PostGIS, pgvector)

Negativas:
- Vertical scaling limits
- Requires DBA expertise

## Alternatives Considered
- MongoDB: No ACID, eventual consistency
- MySQL: Less feature-rich
- CockroachDB: Too complex for MVP
```

## Comandos Útiles

```bash
# Análisis de dependencias
npm ls --depth=0
npm outdated
npm audit

# Bundle analysis
npm run build -- --analyze

# Git bisect para encontrar bugs
git bisect start
git bisect bad HEAD
git bisect good v1.0.0
git bisect run npm test

# Refactoring seguro
# 1. Crear tests para comportamiento actual
# 2. Refactorizar
# 3. Verificar tests pasan
# 4. Commit

# Code metrics
npx complexity-report src/
npx jscpd src/
```

## Recursos

- [Clean Architecture - Uncle Bob](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [Refactoring Guru - Patterns](https://refactoring.guru/design-patterns)
- [Google Testing Blog](https://testing.googleblog.com/)
- [Martin Fowler - Patterns of Enterprise Architecture](https://martinfowler.com/books/eaa.html)
