-- ============================================
-- LogiCore REFACTORED SCHEMA
-- Users as main table with role-specific extensions
-- ============================================

-- Extensiones necesarias
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- TIPOS ENUM
-- ============================================

CREATE TYPE user_role_enum AS ENUM (
    'client',
    'employee'
);

CREATE TYPE inventory_status_enum AS ENUM (
    'in_stock',
    'out_of_stock',
    'reserved',
    'low_stock'
);

CREATE TYPE order_type_enum AS ENUM (
    'local',
    'national',
    'international'
);

CREATE TYPE order_status_enum AS ENUM (
    'pending',
    'in_process',
    'in_transit',
    'completed',
    'cancelled'

);

CREATE TYPE product_status_enum AS ENUM (
    'in_stock',
    'out_of_stock',
    'discontinued'
);

CREATE TYPE employee_position_enum AS ENUM (
    'warehouse',    
    'delivery',       
    'supervisor',
    'admin'
);

CREATE TYPE priority_enum AS ENUM (
    'normal',
    'high',
    'urgent'
);

-- ============================================
-- TABLA PRINCIPAL: USERS
-- ============================================

-- Usuarios (tabla principal con toda la info básica)
CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(255) NOT NULL,
    last_name VARCHAR(255) NOT NULL,
    phone VARCHAR(50),
    role user_role_enum NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================
-- TABLAS ESPECÍFICAS POR ROL (herencia)
-- ============================================

-- Información específica de clientes
CREATE TABLE clients (
    user_id UUID PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    client_number VARCHAR(100) UNIQUE NOT NULL, -- CLT-XXXX
    company_name VARCHAR(255) NOT NULL,
    tax_id VARCHAR(100), -- RFC/Tax ID
    billing_address TEXT,
    allocated_volume INTEGER NOT NULL CHECK (allocated_volume >= 0) -- volumen asignado en m3
);


-- Información específica de operadores
CREATE TABLE employees (
    user_id UUID PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    shift VARCHAR(50), -- morning, afternoon, night
    position employee_position_enum NOT NULL
);

-- ============================================
-- TABLAS DE NEGOCIO (actualizadas)
-- ============================================

CREATE TABLE categories (
    category_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Productos (ahora referencia al user_id del cliente)
CREATE TABLE products (
    product_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_id UUID NOT NULL,
    sku VARCHAR(100) NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    description TEXT,
    category UUID REFERENCES categories(category_id),
    unit VARCHAR(50), -- e.g., box, piece
    unit_weight DECIMAL(10,2) CHECK (unit_weight >= 0), -- peso por unidad
    dimensions VARCHAR(100), -- LxWxH en cm
    stock INTEGER DEFAULT 0 CHECK (stock >= 0),
    state product_status_enum DEFAULT 'in_stock',
    location VARCHAR(100), -- ubicación en el almacén A1-B2-01
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    FOREIGN KEY (client_id) REFERENCES clients(user_id),
    UNIQUE(client_id, sku)
);

-- Órdenes
CREATE TABLE orders (
    order_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_number VARCHAR(100) UNIQUE NOT NULL, -- ORD-XXXX
    client_id UUID NOT NULL,
    order_type order_type_enum NOT NULL,
    status order_status_enum DEFAULT 'pending',
    total_items INTEGER DEFAULT 0,
    notes TEXT,
    order_weight DECIMAL(10,2) CHECK (order_weight >= 0), -- peso total en kg
    order_volume DECIMAL(10,2) CHECK (order_volume >= 0), -- volumen total en m3
    priority priority_enum DEFAULT 'normal',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,

    FOREIGN KEY (client_id) REFERENCES clients(user_id)
);

-- Items de orden
CREATE TABLE order_items (
    item_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID NOT NULL REFERENCES orders(order_id),
    product_id UUID NOT NULL REFERENCES products(product_id),
    items_weight DECIMAL(10,2) CHECK (items_weight >= 0), -- peso total del item en kg
    items_volume DECIMAL(10,2) CHECK (items_volume >= 0), -- volumen total del item en m3
    quantity INTEGER NOT NULL,

    CONSTRAINT item_quantity_positive CHECK (quantity > 0)
);

-- ============================================
-- FUNCIÓN Y TRIGGERS PARA UPDATED_AT
-- ============================================

-- Función para actualizar updated_at automáticamente
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers para actualizar updated_at automáticamente
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_categories_updated_at BEFORE UPDATE ON categories
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_products_updated_at BEFORE UPDATE ON products
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- ÍNDICES PARA OPTIMIZACIÓN DE CONSULTAS
-- ============================================

-- Índices para tabla users
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_active ON users(is_active);
CREATE INDEX idx_users_role_active ON users(role, is_active);

-- Índices para tabla clients
CREATE INDEX idx_clients_client_number ON clients(client_number);
CREATE INDEX idx_clients_company_name ON clients(company_name);

-- Índices para tabla employees
CREATE INDEX idx_employees_position ON employees(position);
CREATE INDEX idx_employees_shift ON employees(shift);

-- Índices para tabla categories
CREATE INDEX idx_categories_name ON categories(name);

-- Índices para tabla products
CREATE INDEX idx_products_client_id ON products(client_id);
CREATE INDEX idx_products_sku ON products(sku);
CREATE INDEX idx_products_client_sku ON products(client_id, sku); -- Ya existe como UNIQUE, pero útil para consultas
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_state ON products(state);
CREATE INDEX idx_products_location ON products(location);
CREATE INDEX idx_products_name ON products(product_name);
CREATE INDEX idx_products_client_state ON products(client_id, state);
CREATE INDEX idx_products_created_at ON products(created_at);

-- Índices para tabla orders
CREATE INDEX idx_orders_client_id ON orders(client_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_type ON orders(order_type);
CREATE INDEX idx_orders_priority ON orders(priority);
CREATE INDEX idx_orders_order_number ON orders(order_number); -- Ya existe como UNIQUE, pero útil para consultas
CREATE INDEX idx_orders_client_status ON orders(client_id, status);
CREATE INDEX idx_orders_created_at ON orders(created_at);
CREATE INDEX idx_orders_completed_at ON orders(completed_at);

-- Índices para tabla order_items
CREATE INDEX idx_order_items_order_id ON order_items(order_id);
CREATE INDEX idx_order_items_product_id ON order_items(product_id);
CREATE INDEX idx_order_items_order_product ON order_items(order_id, product_id);

