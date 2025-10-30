# 🚀 Guía de Deployment en AWS (Free Tier)

Esta guía te llevará paso a paso para desplegar la BookStore API en AWS usando servicios gratuitos.

---

## 📋 Opciones de Deployment

### **Opción 1: EC2 + MongoDB Atlas (Recomendado)**
- ✅ Más control
- ✅ Fácil de debuggear
- ✅ MongoDB Atlas free tier (512MB)
- ✅ EC2 t2.micro free tier (750 horas/mes)

### **Opción 2: AWS App Runner + MongoDB Atlas**
- ✅ Serverless (sin gestionar servidores)
- ✅ Auto-scaling
- ⚠️ Más costoso después del free tier

### **Opción 3: Elastic Beanstalk + DocumentDB**
- ✅ Fácil despliegue
- ⚠️ DocumentDB no tiene free tier

---

## 🎯 Opción 1: EC2 + MongoDB Atlas (PASO A PASO)

### **Fase 1: Configurar MongoDB Atlas (5 min)**

#### 1.1. Crear cuenta en MongoDB Atlas
```
https://www.mongodb.com/cloud/atlas/register
```

#### 1.2. Crear cluster gratuito
1. Click en "Build a Database"
2. Seleccionar **M0 FREE** (512MB)
3. Elegir región cercana (ej: us-east-1)
4. Nombre del cluster: `bookstore-cluster`
5. Click "Create"

#### 1.3. Configurar acceso
1. **Database Access:**
   - Username: `bookstore_user`
   - Password: Genera uno seguro y guárdalo
   - Database User Privileges: `Read and write to any database`

2. **Network Access:**
   - Add IP Address: `0.0.0.0/0` (permitir desde cualquier IP)
   - **Nota:** En producción, restringe a IP de EC2

#### 1.4. Obtener connection string
1. Click en "Connect" en tu cluster
2. Seleccionar "Connect your application"
3. Copiar la URI:
```
mongodb+srv://bookstore_user:<password>@bookstore-cluster.xxxxx.mongodb.net/?retryWrites=true&w=majority
```

---

### **Fase 2: Configurar EC2 en AWS (10 min)**

#### 2.1. Crear instancia EC2
1. Ir a AWS Console → EC2 → Launch Instance
2. **Configuración:**
   - Name: `bookstore-api`
   - AMI: **Ubuntu Server 22.04 LTS (Free tier eligible)**
   - Instance type: **t2.micro** (1 vCPU, 1GB RAM)
   - Key pair: Crear nuevo o usar existente (descarga .pem)
   - Network: Crear security group nuevo

#### 2.2. Configurar Security Group
**Inbound Rules:**
```
SSH      | Port 22   | My IP          (para conectarte)
HTTP     | Port 80   | 0.0.0.0/0      (tráfico web)
HTTPS    | Port 443  | 0.0.0.0/0      (tráfico web seguro)
Custom   | Port 8000 | 0.0.0.0/0      (API - temporal)
```

#### 2.3. Conectar a EC2
**Windows (con PuTTY):**
```bash
# Convertir .pem a .ppk con PuTTYgen primero
# Luego conectar con PuTTY a ubuntu@<IP-PUBLICA>
```

**Linux/Mac:**
```bash
chmod 400 tu-key.pem
ssh -i tu-key.pem ubuntu@<IP-PUBLICA-EC2>
```

---

### **Fase 3: Instalar Docker en EC2 (5 min)**

```bash
# Actualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Agregar usuario a grupo docker
sudo usermod -aG docker ubuntu

# Instalar Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Verificar instalación
docker --version
docker-compose --version

# Cerrar sesión y volver a conectar para aplicar cambios
exit
ssh -i tu-key.pem ubuntu@<IP-PUBLICA-EC2>
```

---

### **Fase 4: Clonar y configurar proyecto (5 min)**

```bash
# Instalar git
sudo apt install git -y

# Clonar repositorio
git clone https://github.com/Shakugantz/PruebaSeek.git
cd PruebaSeek

# Crear archivo .env para producción
nano .env
```

**Contenido del .env:**
```env
# Django Settings
SECRET_KEY=genera-una-clave-super-segura-aqui
DEBUG=False
ALLOWED_HOSTS=<IP-PUBLICA-EC2>,tu-dominio.com
ENVIRONMENT=production

# MongoDB Atlas
MONGODB_URI=mongodb+srv://bookstore_user:<TU-PASSWORD>@bookstore-cluster.xxxxx.mongodb.net/?retryWrites=true&w=majority
MONGODB_DB_NAME=bookstore_production

# JWT
JWT_EXPIRATION_HOURS=24

# CORS
CORS_ALLOWED_ORIGINS=http://<IP-PUBLICA-EC2>
```

**Generar SECRET_KEY segura:**
```bash
python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

### **Fase 5: Desplegar con Docker (5 min)**

```bash
# Construir imagen
docker build -t bookstore-api .

# Ejecutar contenedor
docker run -d \
  --name bookstore-api \
  --restart always \
  -p 8000:8000 \
  --env-file .env \
  bookstore-api

# Verificar que está corriendo
docker ps
docker logs bookstore-api

# Verificar que la API responde
curl http://localhost:8000/api/docs/
```

---

### **Fase 6: Configurar Nginx (opcional pero recomendado) (10 min)**

```bash
# Instalar Nginx
sudo apt install nginx -y

# Crear configuración
sudo nano /etc/nginx/sites-available/bookstore
```

**Contenido:**
```nginx
server {
    listen 80;
    server_name <IP-PUBLICA-EC2>;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

```bash
# Activar sitio
sudo ln -s /etc/nginx/sites-available/bookstore /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default

# Verificar configuración
sudo nginx -t

# Reiniciar Nginx
sudo systemctl restart nginx
sudo systemctl enable nginx
```

---

### **Fase 7: Configurar SSL con Let's Encrypt (opcional - 10 min)**

```bash
# Instalar Certbot
sudo apt install certbot python3-certbot-nginx -y

# Obtener certificado SSL (necesitas un dominio)
sudo certbot --nginx -d tu-dominio.com

# Renovación automática ya está configurada
sudo certbot renew --dry-run
```

---

## ✅ Verificación Final

### **1. Verificar API:**
```bash
curl http://<IP-PUBLICA-EC2>/api/docs/
```

### **2. Verificar MongoDB:**
```bash
# Ver logs del contenedor
docker logs bookstore-api | grep MongoDB
```

### **3. Crear usuario inicial:**
```bash
# Entrar al contenedor
docker exec -it bookstore-api bash

# Crear superuser (opcional si implementaste el comando)
python manage.py createsuperuser
```

### **4. Probar con Postman:**
- Importar colección
- Cambiar `base_url` a `http://<IP-PUBLICA-EC2>`
- Ejecutar Register → Login → Create Book

---

## 🔧 Comandos Útiles

### **Logs:**
```bash
# Logs de la API
docker logs bookstore-api -f

# Logs de Nginx
sudo tail -f /var/log/nginx/error.log
```

### **Reiniciar servicios:**
```bash
# Reiniciar API
docker restart bookstore-api

# Reiniciar Nginx
sudo systemctl restart nginx
```

### **Actualizar código:**
```bash
cd ~/PruebaSeek
git pull
docker build -t bookstore-api .
docker stop bookstore-api
docker rm bookstore-api
docker run -d --name bookstore-api --restart always -p 8000:8000 --env-file .env bookstore-api
```

---

## 💰 Costos Estimados

### **Free Tier (12 meses):**
- EC2 t2.micro: **GRATIS** (750 horas/mes)
- MongoDB Atlas M0: **GRATIS** (512MB, permanente)
- Transfer: **GRATIS** (15GB/mes)

### **Después del Free Tier:**
- EC2 t2.micro: ~$8.50/mes
- MongoDB Atlas M0: **GRATIS** (siempre)
- Transfer: $0.09/GB después de 15GB

**Total estimado:** $8-10/mes después del año gratis

---

## 🐛 Troubleshooting

### **API no responde:**
```bash
# Verificar que el contenedor está corriendo
docker ps

# Ver logs
docker logs bookstore-api

# Verificar puerto
sudo netstat -tlnp | grep 8000
```

### **Error de conexión a MongoDB:**
```bash
# Verificar variables de entorno
docker exec bookstore-api env | grep MONGODB

# Probar conexión desde EC2
curl -I https://bookstore-cluster.xxxxx.mongodb.net
```

### **Nginx 502 Bad Gateway:**
```bash
# Verificar que la API está corriendo
curl http://localhost:8000/api/docs/

# Ver logs de Nginx
sudo tail -f /var/log/nginx/error.log
```

---

## 📚 Recursos Adicionales

- [AWS EC2 Free Tier](https://aws.amazon.com/free/)
- [MongoDB Atlas Free Tier](https://www.mongodb.com/pricing)
- [Docker Documentation](https://docs.docker.com/)
- [Nginx Configuration](https://nginx.org/en/docs/)
- [Let's Encrypt SSL](https://letsencrypt.org/)

---

## 🎉 ¡Listo!

Tu API ahora está desplegada en AWS con:
- ✅ EC2 con Docker
- ✅ MongoDB Atlas
- ✅ Nginx como proxy reverso
- ✅ SSL (opcional)
- ✅ Auto-restart en caso de fallos

**URL de tu API:** `http://<IP-PUBLICA-EC2>/api/docs/`

---

**Desarrollado por Kalin (@Shakugantz)**
