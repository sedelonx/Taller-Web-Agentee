# My App

Aplicación Flask de preguntas y respuestas.

## Puesta en marcha

```sh
uv sync
uv run alembic upgrade head
uv run flask --app myapp run --debug
```

La base local `src/instance/app.db` no se versiona. El repositorio incluye una
plantilla vacía, `src/instance/app.default.db`; al iniciar la app, si `app.db`
no existe, se copia automáticamente. Así cada clon arranca con una base vacía y
los datos locales nunca se suben a Git.

Si ya tenés una base de una versión anterior, podés aplicarle las migraciones
pendientes sin borrar los datos:

```sh
uv run alembic upgrade head
```

## Login

La aplicación usa sesiones del lado del servidor persistidas en la base de
datos (Flask-Session con backend SQLAlchemy, tabla `sessions`). Sin una sesión
válida, cualquier ruta redirige a `/login`.

Para poder iniciar sesión, un usuario debe tener contraseña. Podés asignarla
desde el formulario de usuarios o con la CLI:

```sh
# Crear un usuario nuevo con contraseña
uv run flask --app myapp crear-usuario "Lautaro" --codigo lautaroo --email lautaroo@example.com

# Asignar/cambiar la contraseña de un usuario existente
uv run flask --app myapp set-password cachu
```

Cualquier persona puede crear su propia cuenta desde `/register` (enlazada
desde el login); el email es obligatorio y único. En el login se puede usar el
email, el nombre del usuario o su código.

## Votos y respuesta elegida

Con la sesión iniciada se pueden votar preguntas y respuestas con `+1` o `-1`.
El voto es un toggle por usuario: repetir el mismo sentido lo quita y votar en
el sentido contrario lo cambia.

El autor de una pregunta puede elegir una de sus respuestas. La elegida se
muestra primera en el detalle y queda marcada como **Elegida**. Si el autor
elige otra, la anterior deja de estarlo. Si se elimina la respuesta elegida, la
pregunta queda sin elección.

En la API, cada respuesta incluye `puntaje` y `elegida`, y el detalle las
devuelve con la elegida primero.

## API de preguntas

Los `GET` son públicos. Para crear, editar o eliminar hay que iniciar sesión:
la API usa la misma cookie de sesión que la aplicación web.

| Método | Ruta | Descripción |
| --- | --- | --- |
| `GET` | `/api/preguntas` | Lista todas las preguntas (público). |
| `GET` | `/api/preguntas/<id>` | Detalle con sus respuestas (público). |
| `POST` | `/api/login` | Inicia sesión y devuelve la cookie de sesión. |
| `GET` | `/api/me` | Devuelve el usuario de la sesión actual. |
| `POST` | `/api/logout` | Cierra la sesión. |
| `POST` | `/api/preguntas` | Crea una pregunta (requiere sesión). |
| `PATCH` | `/api/preguntas/<id>` | Actualiza una pregunta propia (requiere sesión). |
| `DELETE` | `/api/preguntas/<id>` | Elimina una pregunta propia (requiere sesión). |

### Login desde Postman

1. Creá un request `POST http://127.0.0.1:5000/api/login` con body JSON:

   ```json
   {
     "identificador": "tu@email.com",
     "password": "tu-contraseña"
   }
   ```

   `identificador` acepta email, nombre de usuario o código.
2. Postman guarda la cookie de sesión automáticamente. Verificá con
   `GET http://127.0.0.1:5000/api/me` (si responde `401`, revisá que las
   cookies estén habilitadas para el dominio).
3. Usá esa misma sesión para `POST`, `PATCH` y `DELETE` sobre
   `/api/preguntas`. Al terminar podés llamar a `POST /api/logout`.

Ejemplo con `curl` (guarda y reutiliza las cookies):

```sh
curl -c cookies.txt -X POST http://127.0.0.1:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"identificador": "tu@email.com", "password": "tu-contraseña"}'

curl -b cookies.txt -X POST http://127.0.0.1:5000/api/preguntas \
  -H "Content-Type: application/json" \
  -d '{"titulo": "¿Cómo funciona Flask?", "categoria": "electronica", "etiquetas": ["flask", "python"]}'
```

Las categorías válidas son `electronica`, `mecanica`, `cocina`, `cultura` y
`otro`. Solo el autor puede modificar o eliminar su pregunta (`403` en caso
contrario).

### Variables de entorno

- `SECRET_KEY`: clave para firmar la cookie de sesión. En producción usá un
  valor aleatorio.
- `DATABASE_URL`: URL de SQLAlchemy (por defecto `sqlite:///app.db`).
- `SESSION_LIFETIME_HOURS`: duración de la sesión en horas (12 por defecto).
- `SESSION_COOKIE_SECURE`: `true` para exigir HTTPS en la cookie de sesión.
