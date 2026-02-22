# ===== 1️⃣ Base image con PHP y Apache =====
FROM php:8.2-apache

# ===== 2️⃣ Instalar extensiones de PHP necesarias =====
RUN apt-get update && apt-get install -y \
    libzip-dev \
    unzip \
    git \
    curl \
    python3 \
    python3-pip \
    && docker-php-ext-install pdo pdo_mysql zip

# ===== 3️⃣ Instalar Composer =====
COPY --from=composer:2 /usr/bin/composer /usr/bin/composer

# ===== 4️⃣ Copiar todo el proyecto =====
WORKDIR /var/www/html
COPY . /var/www/html

# ===== 5️⃣ Instalar dependencias de Laravel =====
RUN composer install --no-dev --optimize-autoloader

# ===== 6️⃣ Instalar dependencias de Python =====
# (asegúrate de tener un requirements.txt en tu proyecto)
RUN pip3 install --no-cache-dir -r requirements.txt

# ===== 7️⃣ Configurar permisos de Laravel =====
RUN chown -R www-data:www-data /var/www/html/storage /var/www/html/bootstrap/cache

# ===== 8️⃣ Exponer el puerto de Apache =====
EXPOSE 80

# ===== 9️⃣ Comando para arrancar Apache =====
CMD ["apache2-foreground"]