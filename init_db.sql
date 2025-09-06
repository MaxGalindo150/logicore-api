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
    'employee', 
    'admin'
);

CREATE TYPE inventory_status_enum AS ENUM (
    'in_stock',
    'out_of_stock',
    'reserved',
    'low_stock'
);

CREATE TYPE movement_type_enum AS ENUM (
    'inbound',
    'outbound',
    'adjustment'
);

CREATE TYPE order_status_enum AS ENUM (
    'pending',
    'completed',
    'cancelled'
);

CREATE TYPE invoice_status_enum AS ENUM (
    'pending',
    'paid',
    'overdue'
);

CREATE TYPE employee_position_enum AS ENUM (
    'warehouse',    
    'delivery',       
    'supervisor'    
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
    company_name VARCHAR(255) NOT NULL,
    tax_id VARCHAR(100), -- RFC/Tax ID
    billing_address TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Información específica de administradores 
CREATE TABLE admins (
    user_id UUID PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Información específica de operadores
CREATE TABLE employees (
    user_id UUID PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    employee_id VARCHAR(50),
    shift VARCHAR(50), -- morning, afternoon, night
    position employee_position_enum NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================
-- TABLAS DE NEGOCIO (actualizadas)
-- ============================================

-- Productos (ahora referencia al user_id del cliente)
CREATE TABLE products (
    product_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_user_id UUID NOT NULL,
    sku VARCHAR(100) NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    FOREIGN KEY (client_user_id) REFERENCES users(user_id),
    UNIQUE(client_user_id, sku)
);

-- Inventario
CREATE TABLE inventory (
    inventory_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    product_id UUID NOT NULL REFERENCES products(product_id),
    client_user_id UUID NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 0,
    status inventory_status_enum DEFAULT 'in_stock',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    FOREIGN KEY (client_user_id) REFERENCES users(user_id),
    CONSTRAINT inventory_quantity_non_negative CHECK (quantity >= 0),
    UNIQUE(product_id)
);

-- Movimientos de inventario
CREATE TABLE inventory_movements (
    movement_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    inventory_id UUID NOT NULL REFERENCES inventory(inventory_id),
    client_user_id UUID NOT NULL,
    operator_user_id UUID,
    movement_type movement_type_enum NOT NULL,
    quantity INTEGER NOT NULL,
    reference_number VARCHAR(100),
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    FOREIGN KEY (client_user_id) REFERENCES users(user_id),
    FOREIGN KEY (operator_user_id) REFERENCES users(user_id),
    CONSTRAINT movement_quantity_positive CHECK (quantity > 0)
);

-- Órdenes
CREATE TABLE orders (
    order_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_user_id UUID NOT NULL,
    order_number VARCHAR(100) UNIQUE NOT NULL,
    order_type movement_type_enum NOT NULL,
    status order_status_enum DEFAULT 'pending',
    total_items INTEGER DEFAULT 0,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    
    FOREIGN KEY (client_user_id) REFERENCES users(user_id)
);

-- Items de orden
CREATE TABLE order_items (
    item_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID NOT NULL REFERENCES orders(order_id),
    product_id UUID NOT NULL REFERENCES products(product_id),
    quantity INTEGER NOT NULL,
    processed_quantity INTEGER DEFAULT 0,
    
    CONSTRAINT item_quantity_positive CHECK (quantity > 0),
    CONSTRAINT processed_quantity_non_negative CHECK (processed_quantity >= 0)
);

-- Facturación
CREATE TABLE invoices (
    invoice_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_user_id UUID NOT NULL,
    invoice_number VARCHAR(100) UNIQUE NOT NULL,
    month DATE NOT NULL, -- Mes facturado
    base_storage_fee DECIMAL(10,2) DEFAULT 0,
    overage_fee DECIMAL(10,2) DEFAULT 0,
    total_amount DECIMAL(10,2) NOT NULL,
    status invoice_status_enum DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    due_date TIMESTAMP WITH TIME ZONE,
    paid_at TIMESTAMP WITH TIME ZONE,
    
    FOREIGN KEY (client_user_id) REFERENCES users(user_id)
);

-- ============================================
-- TRIGGERS PARA UPDATED_AT
-- ============================================

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_inventory_updated_at BEFORE UPDATE ON inventory
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- FUNCIONES ÚTILES
-- ============================================

-- Función para obtener stock disponible
CREATE OR REPLACE FUNCTION get_available_stock(p_product_id UUID)
RETURNS INTEGER AS $$
DECLARE
    current_stock INTEGER;
BEGIN
    SELECT quantity INTO current_stock 
    FROM inventory 
    WHERE product_id = p_product_id;
    
    RETURN COALESCE(current_stock, 0);
END;
$$ LANGUAGE plpgsql;

-- Función para calcular uso mensual de un cliente
CREATE OR REPLACE FUNCTION calculate_monthly_usage(p_client_user_id UUID, p_month DATE)
RETURNS TABLE(
    total_products INTEGER,
    total_quantity INTEGER,
    storage_days INTEGER,
    base_fee DECIMAL,
    overage_fee DECIMAL,
    total_fee DECIMAL
) AS $$
BEGIN
    -- Lógica simplificada para MVP
    RETURN QUERY
    SELECT 
        COUNT(DISTINCT p.product_id)::INTEGER as total_products,
        COALESCE(SUM(i.quantity), 0)::INTEGER as total_quantity,
        30 as storage_days, -- Simplificado
        500.00::DECIMAL as base_fee, -- Base fija para MVP
        CASE 
            WHEN COALESCE(SUM(i.quantity), 0) > 1000 
            THEN (COALESCE(SUM(i.quantity), 0) - 1000) * 0.50
            ELSE 0.00
        END::DECIMAL as overage_fee,
        (500.00 + 
         CASE 
            WHEN COALESCE(SUM(i.quantity), 0) > 1000 
            THEN (COALESCE(SUM(i.quantity), 0) - 1000) * 0.50
            ELSE 0.00
         END)::DECIMAL as total_fee
    FROM products p
    LEFT JOIN inventory i ON p.product_id = i.product_id
    WHERE p.client_user_id = p_client_user_id;
END;
$$ LANGUAGE plpgsql;

-- ============================================
-- ÍNDICES PARA PERFORMANCE
-- ============================================

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_is_active ON users(is_active);

CREATE INDEX idx_products_client_user_id ON products(client_user_id);
CREATE INDEX idx_products_sku ON products(sku);

CREATE INDEX idx_inventory_client_user_id ON inventory(client_user_id);
CREATE INDEX idx_inventory_status ON inventory(status);

CREATE INDEX idx_movements_client_user_id ON inventory_movements(client_user_id);
CREATE INDEX idx_movements_created_at ON inventory_movements(created_at);

CREATE INDEX idx_orders_client_user_id ON orders(client_user_id);
CREATE INDEX idx_orders_status ON orders(status);

-- ============================================
-- CREATE SUPER ADMIN USER (for initial setup)
-- ============================================
INSERT INTO users (email, password_hash, first_name, last_name, role, is_active)
VALUES ('main@eigencore.org', '$2b$12$U0twL9F5Om.oVtRFhNPbxum77AMAelxNuHHtcIefaWxdEYOWKDp6a', 'Super', 'Admin', 'admin', TRUE);

-- Get id of the created super admin user to insert into admins table
INSERT INTO admins (user_id)
SELECT user_id FROM users WHERE email = 'main@eigencore.org';
-- ============================================