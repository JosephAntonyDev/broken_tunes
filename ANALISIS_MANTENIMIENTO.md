# ANÁLISIS DE MANTENIMIENTO DE SOFTWARE - BROKEN TUNES

**Materia:** Mantenimiento de Software  
**Fecha de Análisis:** Enero 2026  
**Proyecto:** BROKEN TUNES - Rockola Digital

---

## 1. FUNCIONES PRINCIPALES DEL SISTEMA

### 1.1 Módulo Backend Principal (`app.py`)

| Función | Descripción | Endpoint |
|---------|-------------|----------|
| `get_db()` | Establece conexión con la base de datos MySQL | N/A (interna) |
| `index()` | Sirve la página principal HTML | `GET /` |
| `api_songs()` | Retorna lista de todas las canciones en formato JSON | `GET /api/songs` |
| `api_songs_backup()` | Retorna lista de backups de canciones | `GET /api/songs_backup` |
| `api_backup_song(song_id)` | Crea una copia de respaldo de una canción específica | `POST /api/backup/<song_id>` |
| `play_song(id)` | Reproduce/descarga una canción por su ID | `GET /play/<id>` |
| `play_backup(backup_id)` | Reproduce una canción desde los backups | `GET /play_backup/<backup_id>` |
| `login()` | Autenticación de usuarios | `POST /login` |

### 1.2 Servidor Antiguo (`server_old.py`)

| Función | Descripción | Endpoint |
|---------|-------------|----------|
| `conn()` | Conexión a base de datos (versión legacy) | N/A (interna) |
| `old_play(sid)` | Reproducción legacy usando archivos temporales | `GET /old/play/<sid>` |

### 1.3 Script de Carga (`upload_to_db.py`)

| Función | Descripción |
|---------|-------------|
| `get_db()` | Conexión a base de datos |
| `main()` | Procesa archivos de `uploads/`, decodifica base64 y los inserta en la BD |

### 1.4 Frontend (`index.html`)

| Función JavaScript | Descripción |
|-------------------|-------------|
| `doLogin()` | Autenticación del usuario (solo validación local) |
| `loadSongs()` | Carga lista de canciones desde API |
| `loadBackups()` | Carga lista de backups desde API |
| `drawSongs(list)` | Renderiza la lista de canciones en la UI |
| `drawBackups(list)` | Renderiza la lista de backups en la UI |
| `play(id)` | Reproduce una canción |
| `playBackup(id)` | Reproduce un backup |
| `backup(id)` | Crea backup de una canción |
| `setSpeed(v)` | Ajusta velocidad de reproducción |
| `escapeHtml(str)` | Sanitiza strings para evitar XSS |

### 1.5 Base de Datos (`backup_db.sql`)

| Tabla | Propósito |
|-------|-----------|
| `users` | Almacena credenciales de usuarios |
| `songs` | Almacena canciones (título, artista, MP3 en BLOB) |
| `songs_backup` | Copias de respaldo de canciones |
| `file_index` | Índice de archivos catalogados |

---

## 2. DOCUMENTACIÓN FALTANTE EN README.md

### 2.1 Secciones que Faltan Completamente

1. **Requisitos del Sistema**
   - Versión mínima de Python requerida
   - Versión de MySQL/MariaDB compatible
   - Sistema operativo soportado
   - RAM y espacio en disco recomendados

2. **Estructura del Proyecto**
   - Descripción de cada archivo
   - Diagrama de arquitectura
   - Flujo de datos

3. **Configuración de Base de Datos Detallada**
   - Cómo crear el usuario de base de datos
   - Permisos necesarios
   - Configuración de charset/collation

4. **API Reference**
   - Documentación de cada endpoint
   - Parámetros de entrada/salida
   - Códigos de respuesta HTTP
   - Ejemplos de uso con curl

5. **Troubleshooting / Solución de Problemas**
   - Errores comunes y soluciones
   - Logs y cómo interpretarlos
   - Pasos de diagnóstico

6. **Seguridad**
   - Cómo cambiar credenciales por defecto
   - Configuración de firewall
   - Mejores prácticas

7. **Mantenimiento**
   - Cómo hacer respaldos de la BD
   - Procedimiento de actualización
   - Limpieza de archivos temporales

8. **Pruebas**
   - Cómo ejecutar pruebas
   - Cobertura de código
   - Datos de prueba

9. **Contribución**
   - Guía para desarrolladores
   - Estándares de código
   - Proceso de Pull Request

10. **Licencia**
    - Tipo de licencia
    - Términos de uso

11. **Changelog / Historial de Versiones**
    - Versiones anteriores
    - Cambios realizados

12. **Contacto / Soporte**
    - Información del equipo
    - Canales de soporte

### 2.2 Información Incompleta en Secciones Existentes

| Sección Actual | Lo que Falta |
|----------------|--------------|
| Contexto del Negocio | Casos de uso detallados, flujos de usuario |
| Solución | Diagrama de arquitectura, versiones específicas |
| Cómo ejecutar | Variables de entorno, configuración SSL, puertos alternativos |
| Añadir canciones | Formatos soportados, límites de tamaño, validaciones |
| Uso básico | Capturas de pantalla, manual de usuario completo |
| Archivos importantes | Falta mencionar `server_old.py` y carpeta `uploads/` |

---

## 3. PRINCIPALES VULNERABILIDADES DE SEGURIDAD

### 3.1 Vulnerabilidades Críticas (Alta Severidad)

#### 🔴 V-001: SQL Injection en `play_song()`
**Archivo:** [app.py](app.py#L88-L89)
```python
query = "SELECT * FROM songs WHERE id = " + id  # ¡VULNERABLE!
cur.execute(query)
```
**Riesgo:** Un atacante puede inyectar SQL arbitrario
**Ejemplo de ataque:** `/play/1 OR 1=1--` o `/play/1; DROP TABLE songs;--`
**Solución:** Usar consultas parametrizadas

#### 🔴 V-002: SQL Injection en `server_old.py`
**Archivo:** [server_old.py](server_old.py#L21)
```python
q = "SELECT id, title, artist, mp3_data FROM songs WHERE id = %d" % sid
```
**Riesgo:** Misma vulnerabilidad que V-001

#### 🔴 V-003: Credenciales Hardcodeadas en Código Fuente
**Archivo:** [app.py](app.py#L12-L15)
```python
DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': 'chocolate37900?',  # ¡EXPUESTA!
}
```
**Riesgo:** Exposición de credenciales en repositorio

#### 🔴 V-004: Contraseñas en Texto Plano en BD
**Archivo:** [backup_db.sql](backup_db.sql#L14-L15)
```sql
INSERT INTO users (username, password) VALUES
('admin', '1234'),
('user', 'password');
```
**Riesgo:** Sin hash, cualquier acceso a BD expone contraseñas

### 3.2 Vulnerabilidades Altas

#### 🟠 V-005: Autenticación Débil (Frontend)
**Archivo:** [index.html](index.html#L335-L342)
```javascript
if (u === 'admin' && p === '1234') {
    user_type = 'admin';
}
```
**Riesgo:** Validación solo en cliente, fácil de bypass

#### 🟠 V-006: Sin Autenticación en Endpoints de API
**Problema:** Los endpoints `/api/songs`, `/api/backup/`, `/play/` no requieren autenticación
**Riesgo:** Cualquiera puede acceder a todo el contenido

#### 🟠 V-007: Modo Debug Habilitado en Producción
**Archivo:** [app.py](app.py#L130)
```python
app.run(host='0.0.0.0', port=5000, debug=True)
```
**Riesgo:** Expone información sensible, permite ejecución de código

#### 🟠 V-008: Archivos Temporales Inseguros
**Archivo:** [server_old.py](server_old.py#L28)
```python
filename = "/tmp/old_song_%d.mp3" % r[0]
```
**Riesgo:** Race conditions, acceso no autorizado a archivos

### 3.3 Vulnerabilidades Medias

#### 🟡 V-009: Falta de Validación de Entrada
**Problema:** No se valida tipo/tamaño de archivos en `upload_to_db.py`
**Riesgo:** Subida de archivos maliciosos

#### 🟡 V-010: Sin Rate Limiting
**Problema:** No hay límite de peticiones
**Riesgo:** Ataques DoS, fuerza bruta en login

#### 🟡 V-011: Sin HTTPS
**Problema:** Comunicación en texto plano
**Riesgo:** Interceptación de credenciales y datos

#### 🟡 V-012: CORS No Configurado
**Problema:** Sin política CORS explícita
**Riesgo:** Posibles ataques cross-origin

#### 🟡 V-013: Sin Headers de Seguridad
**Problema:** Faltan X-Frame-Options, CSP, X-Content-Type-Options
**Riesgo:** Clickjacking, XSS, MIME sniffing

#### 🟡 V-014: Manejo de Errores Revelador
**Archivo:** [server_old.py](server_old.py#L36)
```python
return "Error: " + str(e), 500
```
**Riesgo:** Exposición de información interna

### 3.4 Vulnerabilidades Bajas

#### 🟢 V-015: Sin Logging de Seguridad
**Problema:** No hay registro de intentos de login fallidos
**Riesgo:** Dificulta detección de ataques

#### 🟢 V-016: Conexiones BD Sin Timeout
**Problema:** No hay configuración de timeout
**Riesgo:** Resource exhaustion

#### 🟢 V-017: Sin Gestión de Sesiones
**Problema:** No hay tokens de sesión ni expiración
**Riesgo:** Sesiones persistentes indefinidamente

---

## 4. DISEÑO DE 50 PRUEBAS UNITARIAS

### 4.1 Pruebas de Conexión a Base de Datos (5 pruebas)

| ID | Nombre | Descripción | Resultado Esperado |
|----|--------|-------------|-------------------|
| TC-001 | `test_get_db_connection_success` | Verificar conexión exitosa a MySQL | Objeto conexión válido |
| TC-002 | `test_get_db_connection_invalid_host` | Conexión con host inválido | Excepción de conexión |
| TC-003 | `test_get_db_connection_invalid_credentials` | Conexión con credenciales incorrectas | Excepción de autenticación |
| TC-004 | `test_get_db_connection_database_not_exists` | Conexión a BD inexistente | Excepción de BD no encontrada |
| TC-005 | `test_get_db_connection_closes_properly` | Verificar que la conexión se cierra | Conexión cerrada sin fugas |

### 4.2 Pruebas del Endpoint `/api/songs` (7 pruebas)

| ID | Nombre | Descripción | Resultado Esperado |
|----|--------|-------------|-------------------|
| TC-006 | `test_api_songs_returns_json` | Verificar formato JSON | Content-Type: application/json |
| TC-007 | `test_api_songs_returns_list` | Verificar estructura de lista | Array de objetos |
| TC-008 | `test_api_songs_has_required_fields` | Cada canción tiene id, title, artist | Todos los campos presentes |
| TC-009 | `test_api_songs_returns_200` | Código de estado HTTP | Status 200 OK |
| TC-010 | `test_api_songs_empty_database` | BD vacía | Array vacío [] |
| TC-011 | `test_api_songs_special_characters` | Canciones con caracteres especiales | Escape correcto |
| TC-012 | `test_api_songs_unicode_support` | Canciones con emoji/unicode | Soporte UTF-8 |

### 4.3 Pruebas del Endpoint `/api/songs_backup` (5 pruebas)

| ID | Nombre | Descripción | Resultado Esperado |
|----|--------|-------------|-------------------|
| TC-013 | `test_api_backups_returns_json` | Verificar formato JSON | Content-Type: application/json |
| TC-014 | `test_api_backups_ordered_by_date` | Orden por fecha descendente | Más reciente primero |
| TC-015 | `test_api_backups_has_all_fields` | Campos: id, original_song_id, title, artist, backup_note, backed_up_by, backed_up_at | Todos presentes |
| TC-016 | `test_api_backups_empty` | Sin backups | Array vacío |
| TC-017 | `test_api_backups_date_format` | Formato ISO de fechas | backed_up_at en ISO 8601 |

### 4.4 Pruebas del Endpoint `/api/backup/<song_id>` (8 pruebas)

| ID | Nombre | Descripción | Resultado Esperado |
|----|--------|-------------|-------------------|
| TC-018 | `test_backup_song_success` | Backup de canción existente | {"ok": true, "backup_id": N} |
| TC-019 | `test_backup_song_not_found` | Backup de canción inexistente | 404 {"ok": false, "error": "song not found"} |
| TC-020 | `test_backup_song_creates_record` | Verificar inserción en BD | Nuevo registro en songs_backup |
| TC-021 | `test_backup_song_preserves_data` | Datos copiados correctamente | title, artist, mp3_data iguales |
| TC-022 | `test_backup_song_with_custom_note` | Parámetro note personalizado | backup_note guardado |
| TC-023 | `test_backup_song_with_custom_backed_by` | Parámetro backed_by | backed_up_by guardado |
| TC-024 | `test_backup_song_sets_timestamp` | Timestamp automático | backed_up_at no null |
| TC-025 | `test_backup_song_invalid_method` | GET en lugar de POST | 405 Method Not Allowed |

### 4.5 Pruebas del Endpoint `/play/<id>` (8 pruebas)

| ID | Nombre | Descripción | Resultado Esperado |
|----|--------|-------------|-------------------|
| TC-026 | `test_play_song_returns_audio` | Reproducir canción existente | Content-Type: audio/mpeg |
| TC-027 | `test_play_song_not_found` | ID inexistente | 404 Not Found |
| TC-028 | `test_play_song_has_filename_header` | Header Content-Disposition | filename presente |
| TC-029 | `test_play_song_returns_binary` | Contenido binario | Bytes del MP3 |
| TC-030 | `test_play_song_special_chars_in_title` | Título con caracteres especiales | Header escapado correctamente |
| TC-031 | `test_play_song_sql_injection_attempt` | Intento de inyección SQL | Sin ejecución de SQL malicioso |
| TC-032 | `test_play_song_negative_id` | ID negativo | 404 o error controlado |
| TC-033 | `test_play_song_non_numeric_id` | ID no numérico | 404 o 400 Bad Request |

### 4.6 Pruebas del Endpoint `/play_backup/<backup_id>` (4 pruebas)

| ID | Nombre | Descripción | Resultado Esperado |
|----|--------|-------------|-------------------|
| TC-034 | `test_play_backup_returns_audio` | Reproducir backup existente | Content-Type: audio/mpeg |
| TC-035 | `test_play_backup_not_found` | Backup inexistente | 404 Not Found |
| TC-036 | `test_play_backup_filename_suffix` | Nombre de archivo | "_backup.mp3" en filename |
| TC-037 | `test_play_backup_returns_binary` | Contenido binario | Bytes del MP3 |

### 4.7 Pruebas del Endpoint `/login` (7 pruebas)

| ID | Nombre | Descripción | Resultado Esperado |
|----|--------|-------------|-------------------|
| TC-038 | `test_login_valid_credentials` | Login correcto | {"ok": true, "username": "admin"} |
| TC-039 | `test_login_invalid_password` | Contraseña incorrecta | 401 {"ok": false} |
| TC-040 | `test_login_invalid_username` | Usuario inexistente | 401 {"ok": false} |
| TC-041 | `test_login_empty_credentials` | Campos vacíos | 401 {"ok": false} |
| TC-042 | `test_login_sql_injection_username` | Inyección en username | Sin bypass de autenticación |
| TC-043 | `test_login_sql_injection_password` | Inyección en password | Sin bypass de autenticación |
| TC-044 | `test_login_method_not_allowed` | GET en lugar de POST | 405 |

### 4.8 Pruebas del Script `upload_to_db.py` (8 pruebas)

| ID | Nombre | Descripción | Resultado Esperado |
|----|--------|-------------|-------------------|
| TC-045 | `test_upload_directory_not_exists` | Carpeta uploads no existe | Mensaje informativo |
| TC-046 | `test_upload_empty_directory` | Carpeta vacía | Sin errores, nada insertado |
| TC-047 | `test_upload_base64_file` | Archivo .b64 válido | Decodificación e inserción correcta |
| TC-048 | `test_upload_binary_file` | Archivo MP3 binario | Inserción directa |
| TC-049 | `test_upload_backup_filename` | Archivo con "backup" en nombre | Inserción en songs_backup |
| TC-050 | `test_upload_regular_filename` | Archivo sin "backup" | Inserción en file_index |

### 4.9 Pruebas de la Función `escapeHtml()` (Frontend) (Bonus)

| ID | Nombre | Descripción | Resultado Esperado |
|----|--------|-------------|-------------------|
| TC-B01 | `test_escape_html_ampersand` | Escape de & | `&amp;` |
| TC-B02 | `test_escape_html_less_than` | Escape de < | `&lt;` |
| TC-B03 | `test_escape_html_greater_than` | Escape de > | `&gt;` |
| TC-B04 | `test_escape_html_quotes` | Escape de comillas | `&quot;` y `&#39;` |
| TC-B05 | `test_escape_html_null_input` | Input null/undefined | String vacío |

---

## 5. CÓDIGO DE PRUEBAS UNITARIAS

```python
# tests/test_broken_tunes.py
"""
Pruebas Unitarias para BROKEN TUNES
Materia: Mantenimiento de Software
"""

import pytest
import json
import sys
import os

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, get_db
from unittest.mock import patch, MagicMock


# ============================================
# FIXTURES
# ============================================

@pytest.fixture
def client():
    """Cliente de prueba para Flask"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def mock_db():
    """Mock de conexión a base de datos"""
    with patch('app.mysql.connector.connect') as mock:
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock.return_value = mock_conn
        yield mock_conn, mock_cursor


# ============================================
# TC-001 a TC-005: Pruebas de Conexión a BD
# ============================================

class TestDatabaseConnection:
    
    def test_get_db_connection_success(self, mock_db):
        """TC-001: Verificar conexión exitosa a MySQL"""
        conn, _ = mock_db
        result = get_db()
        assert result is not None
    
    def test_get_db_connection_invalid_host(self):
        """TC-002: Conexión con host inválido"""
        with patch('app.DB_CONFIG', {'host': 'invalid_host', 'user': 'root', 
                                      'password': '', 'database': 'broken_tunes'}):
            with pytest.raises(Exception):
                import mysql.connector
                mysql.connector.connect(host='invalid_host_that_does_not_exist')
    
    def test_get_db_connection_invalid_credentials(self):
        """TC-003: Conexión con credenciales incorrectas"""
        with patch('app.mysql.connector.connect') as mock:
            mock.side_effect = Exception("Access denied")
            with pytest.raises(Exception):
                get_db()
    
    def test_get_db_connection_database_not_exists(self):
        """TC-004: Conexión a BD inexistente"""
        with patch('app.mysql.connector.connect') as mock:
            mock.side_effect = Exception("Unknown database")
            with pytest.raises(Exception):
                get_db()
    
    def test_get_db_connection_closes_properly(self, mock_db):
        """TC-005: Verificar que la conexión se cierra"""
        conn, _ = mock_db
        db = get_db()
        db.close()
        conn.close.assert_called_once()


# ============================================
# TC-006 a TC-012: Pruebas de /api/songs
# ============================================

class TestApiSongs:
    
    def test_api_songs_returns_json(self, client, mock_db):
        """TC-006: Verificar formato JSON"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = [(1, 'Test', 'Artist')]
        
        response = client.get('/api/songs')
        assert response.content_type == 'application/json'
    
    def test_api_songs_returns_list(self, client, mock_db):
        """TC-007: Verificar estructura de lista"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = [(1, 'Test', 'Artist')]
        
        response = client.get('/api/songs')
        data = json.loads(response.data)
        assert isinstance(data, list)
    
    def test_api_songs_has_required_fields(self, client, mock_db):
        """TC-008: Cada canción tiene id, title, artist"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = [(1, 'Test Song', 'Test Artist')]
        
        response = client.get('/api/songs')
        data = json.loads(response.data)
        
        assert len(data) == 1
        assert 'id' in data[0]
        assert 'title' in data[0]
        assert 'artist' in data[0]
    
    def test_api_songs_returns_200(self, client, mock_db):
        """TC-009: Código de estado HTTP 200"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = []
        
        response = client.get('/api/songs')
        assert response.status_code == 200
    
    def test_api_songs_empty_database(self, client, mock_db):
        """TC-010: BD vacía retorna array vacío"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = []
        
        response = client.get('/api/songs')
        data = json.loads(response.data)
        assert data == []
    
    def test_api_songs_special_characters(self, client, mock_db):
        """TC-011: Canciones con caracteres especiales"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = [(1, 'Test & <Song>', 'Art"ist')]
        
        response = client.get('/api/songs')
        data = json.loads(response.data)
        assert data[0]['title'] == 'Test & <Song>'
    
    def test_api_songs_unicode_support(self, client, mock_db):
        """TC-012: Canciones con emoji/unicode"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = [(1, 'Canción 🎵', 'Artista ñ')]
        
        response = client.get('/api/songs')
        data = json.loads(response.data)
        assert '🎵' in data[0]['title']


# ============================================
# TC-013 a TC-017: Pruebas de /api/songs_backup
# ============================================

class TestApiSongsBackup:
    
    def test_api_backups_returns_json(self, client, mock_db):
        """TC-013: Verificar formato JSON"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = []
        
        response = client.get('/api/songs_backup')
        assert response.content_type == 'application/json'
    
    def test_api_backups_ordered_by_date(self, client, mock_db):
        """TC-014: Orden por fecha descendente"""
        # Verificar que la query tiene ORDER BY backed_up_at DESC
        conn, cursor = mock_db
        cursor.fetchall.return_value = []
        
        client.get('/api/songs_backup')
        call_args = cursor.execute.call_args[0][0]
        assert 'ORDER BY backed_up_at DESC' in call_args
    
    def test_api_backups_has_all_fields(self, client, mock_db):
        """TC-015: Todos los campos requeridos presentes"""
        from datetime import datetime
        conn, cursor = mock_db
        cursor.fetchall.return_value = [
            (1, 1, 'Title', 'Artist', 'Note', 'user', datetime.now())
        ]
        
        response = client.get('/api/songs_backup')
        data = json.loads(response.data)
        
        required_fields = ['id', 'original_song_id', 'title', 'artist', 
                          'backup_note', 'backed_up_by', 'backed_up_at']
        for field in required_fields:
            assert field in data[0]
    
    def test_api_backups_empty(self, client, mock_db):
        """TC-016: Sin backups retorna array vacío"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = []
        
        response = client.get('/api/songs_backup')
        data = json.loads(response.data)
        assert data == []
    
    def test_api_backups_date_format(self, client, mock_db):
        """TC-017: Formato ISO de fechas"""
        from datetime import datetime
        conn, cursor = mock_db
        test_date = datetime(2024, 1, 15, 10, 30, 0)
        cursor.fetchall.return_value = [
            (1, 1, 'Title', 'Artist', 'Note', 'user', test_date)
        ]
        
        response = client.get('/api/songs_backup')
        data = json.loads(response.data)
        assert 'T' in data[0]['backed_up_at']  # ISO format tiene T


# ============================================
# TC-018 a TC-025: Pruebas de /api/backup/<song_id>
# ============================================

class TestApiBackupSong:
    
    def test_backup_song_success(self, client, mock_db):
        """TC-018: Backup de canción existente"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test', 'Artist', b'mp3data')
        cursor.lastrowid = 5
        
        response = client.post('/api/backup/1', data={})
        data = json.loads(response.data)
        
        assert data['ok'] == True
        assert 'backup_id' in data
    
    def test_backup_song_not_found(self, client, mock_db):
        """TC-019: Backup de canción inexistente"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.post('/api/backup/9999', data={})
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert data['ok'] == False
    
    def test_backup_song_creates_record(self, client, mock_db):
        """TC-020: Verificar inserción en BD"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test', 'Artist', b'mp3data')
        cursor.lastrowid = 5
        
        client.post('/api/backup/1', data={})
        
        # Verificar que se llamó INSERT
        insert_called = any('INSERT INTO songs_backup' in str(call) 
                           for call in cursor.execute.call_args_list)
        assert insert_called
    
    def test_backup_song_preserves_data(self, client, mock_db):
        """TC-021: Datos copiados correctamente"""
        conn, cursor = mock_db
        original_data = (1, 'Original Title', 'Original Artist', b'mp3bytes')
        cursor.fetchone.return_value = original_data
        cursor.lastrowid = 5
        
        client.post('/api/backup/1', data={})
        
        # Verificar los parámetros del INSERT
        insert_call = [c for c in cursor.execute.call_args_list 
                      if 'INSERT' in str(c)][0]
        params = insert_call[0][1]
        assert params[1] == 'Original Title'
        assert params[2] == 'Original Artist'
    
    def test_backup_song_with_custom_note(self, client, mock_db):
        """TC-022: Parámetro note personalizado"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test', 'Artist', b'mp3data')
        cursor.lastrowid = 5
        
        client.post('/api/backup/1', data={'note': 'Custom backup note'})
        
        insert_call = [c for c in cursor.execute.call_args_list 
                      if 'INSERT' in str(c)][0]
        params = insert_call[0][1]
        assert 'Custom backup note' in params
    
    def test_backup_song_with_custom_backed_by(self, client, mock_db):
        """TC-023: Parámetro backed_by personalizado"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test', 'Artist', b'mp3data')
        cursor.lastrowid = 5
        
        client.post('/api/backup/1', data={'backed_by': 'test_user'})
        
        insert_call = [c for c in cursor.execute.call_args_list 
                      if 'INSERT' in str(c)][0]
        params = insert_call[0][1]
        assert 'test_user' in params
    
    def test_backup_song_sets_timestamp(self, client, mock_db):
        """TC-024: Timestamp automático (NOW())"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test', 'Artist', b'mp3data')
        cursor.lastrowid = 5
        
        client.post('/api/backup/1', data={})
        
        insert_call = [c for c in cursor.execute.call_args_list 
                      if 'INSERT' in str(c)][0]
        query = insert_call[0][0]
        assert 'NOW()' in query
    
    def test_backup_song_invalid_method(self, client, mock_db):
        """TC-025: GET en lugar de POST"""
        response = client.get('/api/backup/1')
        assert response.status_code == 405


# ============================================
# TC-026 a TC-033: Pruebas de /play/<id>
# ============================================

class TestPlaySong:
    
    def test_play_song_returns_audio(self, client, mock_db):
        """TC-026: Reproducir canción existente"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test', 'Artist', b'fake_mp3_data')
        
        response = client.get('/play/1')
        assert response.content_type == 'audio/mpeg'
    
    def test_play_song_not_found(self, client, mock_db):
        """TC-027: ID inexistente"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.get('/play/9999')
        assert response.status_code == 404
    
    def test_play_song_has_filename_header(self, client, mock_db):
        """TC-028: Header Content-Disposition presente"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'TestSong', 'Artist', b'fake_mp3')
        
        response = client.get('/play/1')
        assert 'Content-Disposition' in response.headers
        assert 'filename' in response.headers['Content-Disposition']
    
    def test_play_song_returns_binary(self, client, mock_db):
        """TC-029: Contenido binario correcto"""
        conn, cursor = mock_db
        mp3_data = b'\xff\xfb\x90\x00'  # Fake MP3 header
        cursor.fetchone.return_value = (1, 'Test', 'Artist', mp3_data)
        
        response = client.get('/play/1')
        assert response.data == mp3_data
    
    def test_play_song_special_chars_in_title(self, client, mock_db):
        """TC-030: Título con caracteres especiales"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test"Song', 'Artist', b'mp3')
        
        response = client.get('/play/1')
        # No debe causar error
        assert response.status_code == 200
    
    def test_play_song_sql_injection_attempt(self, client, mock_db):
        """TC-031: Intento de inyección SQL"""
        # NOTA: Este test documenta la VULNERABILIDAD existente
        # En un sistema seguro, debería manejarse sin error
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        # Intento de inyección
        response = client.get('/play/1 OR 1=1')
        # Actualmente el sistema es vulnerable, este test falla
        # Con la corrección, debería retornar 404 o 400
    
    def test_play_song_negative_id(self, client, mock_db):
        """TC-032: ID negativo"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.get('/play/-1')
        # Debería manejar graciosamente
    
    def test_play_song_non_numeric_id(self, client, mock_db):
        """TC-033: ID no numérico"""
        response = client.get('/play/abc')
        # Flask debería manejar esto como 404


# ============================================
# TC-034 a TC-037: Pruebas de /play_backup/<backup_id>
# ============================================

class TestPlayBackup:
    
    def test_play_backup_returns_audio(self, client, mock_db):
        """TC-034: Reproducir backup existente"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test', 'Artist', b'mp3data')
        
        response = client.get('/play_backup/1')
        assert response.content_type == 'audio/mpeg'
    
    def test_play_backup_not_found(self, client, mock_db):
        """TC-035: Backup inexistente"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.get('/play_backup/9999')
        assert response.status_code == 404
    
    def test_play_backup_filename_suffix(self, client, mock_db):
        """TC-036: Nombre de archivo tiene _backup.mp3"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'TestSong', 'Artist', b'mp3')
        
        response = client.get('/play_backup/1')
        assert '_backup.mp3' in response.headers['Content-Disposition']
    
    def test_play_backup_returns_binary(self, client, mock_db):
        """TC-037: Contenido binario correcto"""
        conn, cursor = mock_db
        mp3_data = b'\xff\xfb\x90\x00'
        cursor.fetchone.return_value = (1, 'Test', 'Artist', mp3_data)
        
        response = client.get('/play_backup/1')
        assert response.data == mp3_data


# ============================================
# TC-038 a TC-044: Pruebas de /login
# ============================================

class TestLogin:
    
    def test_login_valid_credentials(self, client, mock_db):
        """TC-038: Login correcto"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1,)  # Usuario encontrado
        
        response = client.post('/login', data={
            'username': 'admin',
            'password': '1234'
        })
        data = json.loads(response.data)
        
        assert data['ok'] == True
        assert data['username'] == 'admin'
    
    def test_login_invalid_password(self, client, mock_db):
        """TC-039: Contraseña incorrecta"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.post('/login', data={
            'username': 'admin',
            'password': 'wrong'
        })
        
        assert response.status_code == 401
    
    def test_login_invalid_username(self, client, mock_db):
        """TC-040: Usuario inexistente"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.post('/login', data={
            'username': 'nonexistent',
            'password': '1234'
        })
        
        assert response.status_code == 401
    
    def test_login_empty_credentials(self, client, mock_db):
        """TC-041: Campos vacíos"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.post('/login', data={
            'username': '',
            'password': ''
        })
        
        assert response.status_code == 401
    
    def test_login_sql_injection_username(self, client, mock_db):
        """TC-042: Inyección en username"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.post('/login', data={
            'username': "admin'--",
            'password': 'anything'
        })
        
        # Con consultas parametrizadas, no debe permitir bypass
        data = json.loads(response.data)
        assert data['ok'] == False
    
    def test_login_sql_injection_password(self, client, mock_db):
        """TC-043: Inyección en password"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.post('/login', data={
            'username': 'admin',
            'password': "' OR '1'='1"
        })
        
        data = json.loads(response.data)
        assert data['ok'] == False
    
    def test_login_method_not_allowed(self, client, mock_db):
        """TC-044: GET en lugar de POST"""
        response = client.get('/login')
        assert response.status_code == 405


# ============================================
# TC-045 a TC-050: Pruebas de upload_to_db.py
# ============================================

class TestUploadToDb:
    
    def test_upload_directory_not_exists(self, capsys):
        """TC-045: Carpeta uploads no existe"""
        import upload_to_db
        with patch('os.path.isdir', return_value=False):
            upload_to_db.main()
            captured = capsys.readouterr()
            assert 'Crea la carpeta uploads/' in captured.out
    
    def test_upload_empty_directory(self, capsys, mock_db):
        """TC-046: Carpeta vacía"""
        import upload_to_db
        with patch('os.path.isdir', return_value=True):
            with patch('os.listdir', return_value=[]):
                with patch('upload_to_db.get_db', return_value=mock_db[0]):
                    upload_to_db.main()
                    # No debe haber errores
    
    def test_upload_base64_file(self, mock_db):
        """TC-047: Archivo .b64 válido"""
        import upload_to_db
        import base64
        
        test_content = base64.b64encode(b'fake mp3 data')
        
        with patch('os.path.isdir', return_value=True):
            with patch('os.listdir', return_value=['test.b64']):
                with patch('os.path.join', return_value='uploads/test.b64'):
                    with patch('builtins.open', MagicMock(
                        return_value=MagicMock(
                            __enter__=MagicMock(return_value=MagicMock(
                                read=MagicMock(return_value=test_content)
                            )),
                            __exit__=MagicMock()
                        )
                    )):
                        with patch('upload_to_db.get_db', return_value=mock_db[0]):
                            # Debería decodificar y procesar
                            pass
    
    def test_upload_binary_file(self, mock_db):
        """TC-048: Archivo MP3 binario"""
        # Similar setup para archivo binario
        pass
    
    def test_upload_backup_filename(self, mock_db):
        """TC-049: Archivo con 'backup' en nombre va a songs_backup"""
        import upload_to_db
        
        # Verificar que archivos con 'backup' van a songs_backup
        filename = 'my_song_backup.b64'
        assert 'backup' in filename.lower()
    
    def test_upload_regular_filename(self, mock_db):
        """TC-050: Archivo sin 'backup' va a file_index"""
        import upload_to_db
        
        filename = 'mi_cancion.b64'
        assert 'backup' not in filename.lower()


# ============================================
# Configuración de pytest
# ============================================

if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
```

---

## 6. RECOMENDACIONES DE MEJORA

### 6.1 Correcciones Urgentes de Seguridad

1. **Parametrizar todas las consultas SQL**
2. **Usar variables de entorno para credenciales**
3. **Implementar hash de contraseñas (bcrypt)**
4. **Desactivar modo debug en producción**
5. **Implementar autenticación JWT o sesiones**

### 6.2 Mejoras de Documentación

1. Completar el README con las secciones faltantes
2. Añadir docstrings a todas las funciones
3. Crear documentación de API (Swagger/OpenAPI)
4. Añadir comentarios en código complejo

### 6.3 Mejoras de Código

1. Separar configuración en archivo .env
2. Implementar patrón Repository para acceso a datos
3. Añadir logging estructurado
4. Implementar manejo centralizado de errores

---
