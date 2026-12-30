<picture>
  <source media="(max-width: 600px)" srcset="./media/portada-movil.svg">
  <img src="./media/portada.svg" width="100%" alt="Reconocimiento facial desde PowerShell. Un barrido localiza un rostro, marca cinco puntos y lo compara con la base local.">
</picture>

**Inicia sesión con tu rostro desde PowerShell.** La consola guía a la persona y Python, con OpenCV, detecta el rostro, comprueba que no sea una foto y lo compara con los usuarios registrados. Las imágenes y los datos se quedan en tu equipo.

PowerShell · Python · OpenCV · [Probarlo](#probarlo) · [Cómo decide](#cómo-decide) · [Privacidad](#privacidad-y-límites)

## Qué ves al entrar

![Pantalla de acceso concedido a Usuario Demo, con 71 % de confianza.](media/acceso-concedido.svg)

*Pantalla real del programa con datos de ejemplo.*

El menú también permite registrar usuarios, consultar sus datos y eliminarlos.

![Menú principal con cuatro opciones: registrar, iniciar sesión, gestionar usuarios y salir.](media/menu.svg)

## Cómo decide

```mermaid
flowchart TD
    Camara["Cámara"] --> YuNet["YuNet detecta<br/>el rostro"]
    YuNet --> Vida{"¿Es una<br/>persona real?"}
    Vida -->|Sí| SFace["SFace genera<br/>128 números"]
    Vida -->|No| Espera["No permite<br/>capturar"]
    SFace --> Compara{"¿Se parece<br/>lo suficiente?"}
    Compara --->|Sí| Concedido["Acceso<br/>concedido"]
    Compara -->|No| Denegado["Acceso<br/>denegado"]
```

| Decisión | Qué resuelve |
| --- | --- |
| **Dos modelos para la prueba de vida** | Uno separa rostros reales de falsos y otro busca fotos impresas y pantallas. Se usa siempre la puntuación más baja de los dos. |
| **Promediar varios fotogramas** | Un solo fotograma da resultados inestables. La captura exige al menos 6 muestras y un promedio de 0,70. |
| **Dos filtros de similitud** | Primero se aplica el umbral de 0,363 que recomienda OpenCV. Después se exige un 30 % de confianza, que equivale a una similitud aproximada de 0,55. |
| **Evitar registros repetidos** | Un rostro ya registrado no puede volver a usarse con otro nombre de usuario. |
| **Separar consola y visión** | PowerShell muestra la interfaz y cada script de Python responde en JSON, así que ambas partes se pueden cambiar por separado. |

La comparación está en [`recognize_face.py`](python/recognize_face.py) y la prueba de vida en [`anti_spoof.py`](python/anti_spoof.py).

## Probarlo

Necesitas Windows 10 u 11, Python 3.8 o superior y una cámara.

```powershell
git clone https://github.com/AlanGabriel2/reconocimiento_facial_powershell.git
cd reconocimiento_facial_powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
powershell -ExecutionPolicy Bypass -File .\FacialRecognition.ps1
```

`setup.ps1` crea un entorno virtual, instala NumPy y OpenCV y descarga los cuatro modelos. Solo hace falta ejecutarlo una vez.

Después, elige **1** para registrarte y **2** para iniciar sesión. Cuando la cámara reconozca un rostro real, pulsa `Espacio` para capturar o `Esc` para cancelar.

## Privacidad y límites

Antes de registrar a alguien, el programa explica qué guarda y pide escribir `ACEPTO`.

![Aviso de consentimiento con los datos que se guardan y los derechos de la persona.](media/consentimiento.svg)

- La foto se guarda en `faces/` y los datos en `database/users.json`. Git ignora ambos para que no se publiquen por error.
- **Los datos no están cifrados.** Quien tenga acceso a esas carpetas puede leerlos.
- Si faltan los modelos de prueba de vida, el programa avisa y continúa sin esa comprobación.
- Es un proyecto de aprendizaje. No sustituye el inicio de sesión de Windows ni un sistema de seguridad auditado.

<details>
<summary>Archivos del proyecto</summary>

| Archivo | Responsabilidad |
| --- | --- |
| [`FacialRecognition.ps1`](FacialRecognition.ps1) | Menú, consentimiento y resultados |
| [`setup.ps1`](setup.ps1) | Instalación y descarga de modelos |
| [`python/capture_face.py`](python/capture_face.py) | Cámara y detección en vivo |
| [`python/anti_spoof.py`](python/anti_spoof.py) | Prueba de vida |
| [`python/register_face.py`](python/register_face.py) | Registro de usuarios |
| [`python/recognize_face.py`](python/recognize_face.py) | Comparación e inicio de sesión |
| [`python/manage_users.py`](python/manage_users.py) | Consulta y eliminación de usuarios |

</details>

## Modelos y licencia

YuNet y SFace provienen de [OpenCV Zoo](https://github.com/opencv/opencv_zoo). Los modelos de prueba de vida son de [Face-AntiSpoofing](https://github.com/hairymax/Face-AntiSpoofing). Cada uno conserva su propia licencia.

El código de este proyecto se publica con la [licencia MIT](LICENSE).
