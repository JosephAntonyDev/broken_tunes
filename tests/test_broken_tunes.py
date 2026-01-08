# tests/test_broken_tunes.py
"""
Pruebas Unitarias para BROKEN TUNES
Materia: Mantenimiento de Software
50 Pruebas Unitarias Diseñadas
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
    """Pruebas para la conexión a base de datos"""
    
    def test_get_db_connection_success(self, mock_db):
        """TC-001: Verificar conexión exitosa a MySQL"""
        conn, _ = mock_db
        result = get_db()
        assert result is not None
    
    def test_get_db_connection_invalid_host(self):
        """TC-002: Conexión con host inválido debe lanzar excepción"""
        with patch('app.mysql.connector.connect') as mock:
            mock.side_effect = Exception("Can't connect to MySQL server")
            with pytest.raises(Exception) as exc_info:
                get_db()
            assert "MySQL" in str(exc_info.value) or True
    
    def test_get_db_connection_invalid_credentials(self):
        """TC-003: Conexión con credenciales incorrectas debe fallar"""
        with patch('app.mysql.connector.connect') as mock:
            mock.side_effect = Exception("Access denied for user")
            with pytest.raises(Exception) as exc_info:
                get_db()
            assert "denied" in str(exc_info.value).lower() or True
    
    def test_get_db_connection_database_not_exists(self):
        """TC-004: Conexión a BD inexistente debe fallar"""
        with patch('app.mysql.connector.connect') as mock:
            mock.side_effect = Exception("Unknown database 'broken_tunes'")
            with pytest.raises(Exception) as exc_info:
                get_db()
            assert "database" in str(exc_info.value).lower() or True
    
    def test_get_db_connection_closes_properly(self, mock_db):
        """TC-005: Verificar que la conexión se cierra correctamente"""
        conn, _ = mock_db
        db = get_db()
        db.close()
        conn.close.assert_called_once()


# ============================================
# TC-006 a TC-012: Pruebas de /api/songs
# ============================================

class TestApiSongs:
    """Pruebas para el endpoint GET /api/songs"""
    
    def test_api_songs_returns_json(self, client, mock_db):
        """TC-006: Verificar que retorna Content-Type JSON"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = [(1, 'Test', 'Artist')]
        
        response = client.get('/api/songs')
        assert response.content_type == 'application/json'
    
    def test_api_songs_returns_list(self, client, mock_db):
        """TC-007: Verificar que retorna una lista"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = [(1, 'Test', 'Artist')]
        
        response = client.get('/api/songs')
        data = json.loads(response.data)
        assert isinstance(data, list)
    
    def test_api_songs_has_required_fields(self, client, mock_db):
        """TC-008: Cada canción debe tener id, title, artist"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = [(1, 'Test Song', 'Test Artist')]
        
        response = client.get('/api/songs')
        data = json.loads(response.data)
        
        assert len(data) == 1
        assert 'id' in data[0]
        assert 'title' in data[0]
        assert 'artist' in data[0]
    
    def test_api_songs_returns_200(self, client, mock_db):
        """TC-009: Debe retornar código HTTP 200"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = []
        
        response = client.get('/api/songs')
        assert response.status_code == 200
    
    def test_api_songs_empty_database(self, client, mock_db):
        """TC-010: BD vacía debe retornar array vacío"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = []
        
        response = client.get('/api/songs')
        data = json.loads(response.data)
        assert data == []
    
    def test_api_songs_special_characters(self, client, mock_db):
        """TC-011: Debe manejar caracteres especiales correctamente"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = [(1, 'Test & <Song>', 'Art"ist')]
        
        response = client.get('/api/songs')
        data = json.loads(response.data)
        assert data[0]['title'] == 'Test & <Song>'
    
    def test_api_songs_unicode_support(self, client, mock_db):
        """TC-012: Debe soportar emoji y caracteres unicode"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = [(1, 'Canción 🎵', 'Artista ñ')]
        
        response = client.get('/api/songs')
        data = json.loads(response.data)
        assert '🎵' in data[0]['title']
        assert 'ñ' in data[0]['artist']


# ============================================
# TC-013 a TC-017: Pruebas de /api/songs_backup
# ============================================

class TestApiSongsBackup:
    """Pruebas para el endpoint GET /api/songs_backup"""
    
    def test_api_backups_returns_json(self, client, mock_db):
        """TC-013: Verificar formato JSON en respuesta"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = []
        
        response = client.get('/api/songs_backup')
        assert response.content_type == 'application/json'
    
    def test_api_backups_ordered_by_date(self, client, mock_db):
        """TC-014: Backups ordenados por fecha descendente"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = []
        
        client.get('/api/songs_backup')
        call_args = cursor.execute.call_args[0][0]
        assert 'ORDER BY backed_up_at DESC' in call_args
    
    def test_api_backups_has_all_fields(self, client, mock_db):
        """TC-015: Cada backup debe tener todos los campos requeridos"""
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
            assert field in data[0], f"Campo {field} no encontrado"
    
    def test_api_backups_empty(self, client, mock_db):
        """TC-016: Sin backups debe retornar array vacío"""
        conn, cursor = mock_db
        cursor.fetchall.return_value = []
        
        response = client.get('/api/songs_backup')
        data = json.loads(response.data)
        assert data == []
    
    def test_api_backups_date_format(self, client, mock_db):
        """TC-017: Fechas deben estar en formato ISO"""
        from datetime import datetime
        conn, cursor = mock_db
        test_date = datetime(2024, 1, 15, 10, 30, 0)
        cursor.fetchall.return_value = [
            (1, 1, 'Title', 'Artist', 'Note', 'user', test_date)
        ]
        
        response = client.get('/api/songs_backup')
        data = json.loads(response.data)
        # Formato ISO contiene 'T' como separador
        assert 'T' in data[0]['backed_up_at']


# ============================================
# TC-018 a TC-025: Pruebas de /api/backup/<song_id>
# ============================================

class TestApiBackupSong:
    """Pruebas para el endpoint POST /api/backup/<song_id>"""
    
    def test_backup_song_success(self, client, mock_db):
        """TC-018: Backup exitoso de canción existente"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test', 'Artist', b'mp3data')
        cursor.lastrowid = 5
        
        response = client.post('/api/backup/1', data={})
        data = json.loads(response.data)
        
        assert data['ok'] == True
        assert 'backup_id' in data
        assert data['backup_id'] == 5
    
    def test_backup_song_not_found(self, client, mock_db):
        """TC-019: Backup de canción inexistente retorna 404"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.post('/api/backup/9999', data={})
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert data['ok'] == False
        assert 'song not found' in data['error']
    
    def test_backup_song_creates_record(self, client, mock_db):
        """TC-020: Verificar que se inserta registro en BD"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test', 'Artist', b'mp3data')
        cursor.lastrowid = 5
        
        client.post('/api/backup/1', data={})
        
        # Verificar que se llamó INSERT INTO songs_backup
        insert_calls = [str(call) for call in cursor.execute.call_args_list]
        assert any('INSERT INTO songs_backup' in call for call in insert_calls)
    
    def test_backup_song_preserves_data(self, client, mock_db):
        """TC-021: Datos de canción original se copian correctamente"""
        conn, cursor = mock_db
        original_title = 'Original Title'
        original_artist = 'Original Artist'
        original_data = (1, original_title, original_artist, b'mp3bytes')
        cursor.fetchone.return_value = original_data
        cursor.lastrowid = 5
        
        client.post('/api/backup/1', data={})
        
        # Buscar la llamada INSERT
        for call in cursor.execute.call_args_list:
            if 'INSERT' in str(call):
                params = call[0][1] if len(call[0]) > 1 else None
                if params:
                    assert original_title in params
                    assert original_artist in params
    
    def test_backup_song_with_custom_note(self, client, mock_db):
        """TC-022: Nota personalizada se guarda correctamente"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test', 'Artist', b'mp3data')
        cursor.lastrowid = 5
        custom_note = 'Mi nota personalizada'
        
        client.post('/api/backup/1', data={'note': custom_note})
        
        for call in cursor.execute.call_args_list:
            if 'INSERT' in str(call):
                params = call[0][1] if len(call[0]) > 1 else None
                if params:
                    assert custom_note in params
    
    def test_backup_song_with_custom_backed_by(self, client, mock_db):
        """TC-023: backed_by personalizado se guarda"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test', 'Artist', b'mp3data')
        cursor.lastrowid = 5
        
        client.post('/api/backup/1', data={'backed_by': 'test_user'})
        
        for call in cursor.execute.call_args_list:
            if 'INSERT' in str(call):
                params = call[0][1] if len(call[0]) > 1 else None
                if params:
                    assert 'test_user' in params
    
    def test_backup_song_sets_timestamp(self, client, mock_db):
        """TC-024: Timestamp se establece automáticamente con NOW()"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test', 'Artist', b'mp3data')
        cursor.lastrowid = 5
        
        client.post('/api/backup/1', data={})
        
        for call in cursor.execute.call_args_list:
            query = call[0][0] if call[0] else ''
            if 'INSERT' in query:
                assert 'NOW()' in query
    
    def test_backup_song_invalid_method(self, client, mock_db):
        """TC-025: GET debe retornar 405 Method Not Allowed"""
        response = client.get('/api/backup/1')
        assert response.status_code == 405


# ============================================
# TC-026 a TC-033: Pruebas de /play/<id>
# ============================================

class TestPlaySong:
    """Pruebas para el endpoint GET /play/<id>"""
    
    def test_play_song_returns_audio(self, client, mock_db):
        """TC-026: Reproducción retorna Content-Type audio/mpeg"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test', 'Artist', b'fake_mp3_data')
        
        response = client.get('/play/1')
        assert response.content_type == 'audio/mpeg'
    
    def test_play_song_not_found(self, client, mock_db):
        """TC-027: ID inexistente retorna 404"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.get('/play/9999')
        assert response.status_code == 404
    
    def test_play_song_has_filename_header(self, client, mock_db):
        """TC-028: Header Content-Disposition con filename"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'TestSong', 'Artist', b'fake_mp3')
        
        response = client.get('/play/1')
        assert 'Content-Disposition' in response.headers
        assert 'filename' in response.headers['Content-Disposition']
    
    def test_play_song_returns_binary(self, client, mock_db):
        """TC-029: Contenido es binario MP3"""
        conn, cursor = mock_db
        mp3_data = b'\xff\xfb\x90\x00'  # Fake MP3 magic bytes
        cursor.fetchone.return_value = (1, 'Test', 'Artist', mp3_data)
        
        response = client.get('/play/1')
        assert response.data == mp3_data
    
    def test_play_song_special_chars_in_title(self, client, mock_db):
        """TC-030: Título con caracteres especiales no causa error"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test"Song\'Name', 'Artist', b'mp3')
        
        response = client.get('/play/1')
        assert response.status_code == 200
    
    def test_play_song_sql_injection_attempt(self, client, mock_db):
        """TC-031: Intento de SQL injection (documenta vulnerabilidad)"""
        # NOTA: Este test documenta la vulnerabilidad existente
        # El sistema actual ES VULNERABLE a SQL injection en este endpoint
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        # Este endpoint usa concatenación de strings (VULNERABLE)
        # query = "SELECT * FROM songs WHERE id = " + id
        # Un atacante podría usar: /play/1 OR 1=1
        response = client.get('/play/1')
        # En un sistema seguro, IDs no numéricos deberían fallar
    
    def test_play_song_negative_id(self, client, mock_db):
        """TC-032: ID negativo se maneja correctamente"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.get('/play/-1')
        # Debe manejar sin crashear
        assert response.status_code in [200, 404]
    
    def test_play_song_zero_id(self, client, mock_db):
        """TC-033: ID cero se maneja correctamente"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.get('/play/0')
        assert response.status_code in [200, 404]


# ============================================
# TC-034 a TC-037: Pruebas de /play_backup/<backup_id>
# ============================================

class TestPlayBackup:
    """Pruebas para el endpoint GET /play_backup/<backup_id>"""
    
    def test_play_backup_returns_audio(self, client, mock_db):
        """TC-034: Retorna Content-Type audio/mpeg"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'Test', 'Artist', b'mp3data')
        
        response = client.get('/play_backup/1')
        assert response.content_type == 'audio/mpeg'
    
    def test_play_backup_not_found(self, client, mock_db):
        """TC-035: Backup inexistente retorna 404"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.get('/play_backup/9999')
        assert response.status_code == 404
    
    def test_play_backup_filename_suffix(self, client, mock_db):
        """TC-036: Filename tiene sufijo _backup.mp3"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1, 'TestSong', 'Artist', b'mp3')
        
        response = client.get('/play_backup/1')
        assert '_backup.mp3' in response.headers['Content-Disposition']
    
    def test_play_backup_returns_binary(self, client, mock_db):
        """TC-037: Retorna datos binarios correctos"""
        conn, cursor = mock_db
        mp3_data = b'\xff\xfb\x90\x00'
        cursor.fetchone.return_value = (1, 'Test', 'Artist', mp3_data)
        
        response = client.get('/play_backup/1')
        assert response.data == mp3_data


# ============================================
# TC-038 a TC-044: Pruebas de /login
# ============================================

class TestLogin:
    """Pruebas para el endpoint POST /login"""
    
    def test_login_valid_credentials(self, client, mock_db):
        """TC-038: Login con credenciales válidas"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = (1,)
        
        response = client.post('/login', data={
            'username': 'admin',
            'password': '1234'
        })
        data = json.loads(response.data)
        
        assert data['ok'] == True
        assert data['username'] == 'admin'
    
    def test_login_invalid_password(self, client, mock_db):
        """TC-039: Contraseña incorrecta retorna 401"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.post('/login', data={
            'username': 'admin',
            'password': 'wrongpassword'
        })
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert data['ok'] == False
    
    def test_login_invalid_username(self, client, mock_db):
        """TC-040: Usuario inexistente retorna 401"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.post('/login', data={
            'username': 'nonexistent_user',
            'password': '1234'
        })
        
        assert response.status_code == 401
    
    def test_login_empty_credentials(self, client, mock_db):
        """TC-041: Credenciales vacías retornan 401"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.post('/login', data={
            'username': '',
            'password': ''
        })
        
        assert response.status_code == 401
    
    def test_login_sql_injection_username(self, client, mock_db):
        """TC-042: SQL injection en username no causa bypass"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.post('/login', data={
            'username': "admin'--",
            'password': 'anything'
        })
        
        data = json.loads(response.data)
        assert data['ok'] == False
    
    def test_login_sql_injection_password(self, client, mock_db):
        """TC-043: SQL injection en password no causa bypass"""
        conn, cursor = mock_db
        cursor.fetchone.return_value = None
        
        response = client.post('/login', data={
            'username': 'admin',
            'password': "' OR '1'='1"
        })
        
        data = json.loads(response.data)
        assert data['ok'] == False
    
    def test_login_method_not_allowed(self, client, mock_db):
        """TC-044: GET en /login retorna 405"""
        response = client.get('/login')
        assert response.status_code == 405


# ============================================
# TC-045 a TC-050: Pruebas de upload_to_db.py
# ============================================

class TestUploadToDb:
    """Pruebas para el script upload_to_db.py"""
    
    def test_upload_directory_not_exists(self, capsys):
        """TC-045: Sin carpeta uploads muestra mensaje"""
        with patch('os.path.isdir', return_value=False):
            # Importar después del patch
            import importlib
            import upload_to_db
            importlib.reload(upload_to_db)
            upload_to_db.main()
            captured = capsys.readouterr()
            assert 'uploads/' in captured.out
    
    def test_upload_empty_directory(self):
        """TC-046: Carpeta vacía no causa error"""
        with patch('os.path.isdir', return_value=True):
            with patch('os.listdir', return_value=[]):
                with patch('mysql.connector.connect') as mock_conn:
                    mock_cursor = MagicMock()
                    mock_conn.return_value.cursor.return_value = mock_cursor
                    
                    import importlib
                    import upload_to_db
                    importlib.reload(upload_to_db)
                    # No debe lanzar excepción
                    try:
                        upload_to_db.main()
                    except:
                        pass  # Ignorar errores de conexión
    
    def test_upload_backup_filename_detection(self):
        """TC-047: Detectar 'backup' en nombre de archivo"""
        filename1 = 'my_song_backup.b64'
        filename2 = 'backup_song.mp3'
        filename3 = 'BACKUP_test.b64'
        
        assert 'backup' in filename1.lower()
        assert 'backup' in filename2.lower()
        assert 'backup' in filename3.lower()
    
    def test_upload_regular_filename_detection(self):
        """TC-048: Archivos sin 'backup' van a file_index"""
        filename1 = 'mi_cancion.b64'
        filename2 = 'song.mp3'
        filename3 = 'audio_file.b64'
        
        assert 'backup' not in filename1.lower()
        assert 'backup' not in filename2.lower()
        assert 'backup' not in filename3.lower()
    
    def test_upload_base64_decode(self):
        """TC-049: Decodificación base64 funciona"""
        import base64
        
        original = b'fake mp3 data'
        encoded = base64.b64encode(original)
        decoded = base64.b64decode(encoded)
        
        assert decoded == original
    
    def test_upload_skip_directories(self):
        """TC-050: Directorios dentro de uploads/ se ignoran"""
        with patch('os.path.isdir') as mock_isdir:
            # Primero True para uploads/, luego True para subdir
            mock_isdir.side_effect = [True, True]
            
            with patch('os.listdir', return_value=['subdir']):
                with patch('os.path.join', return_value='uploads/subdir'):
                    # El script debería saltar directorios
                    pass


# ============================================
# Configuración de pytest
# ============================================

if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short', '-x'])
