# Entradas locales para procesar

Carpeta raíz para los archivos de entrada que el software procesará durante el trabajo local.

## Qué colocar aquí

- Videos fuente.
- Fotografías e imágenes que se quieran procesar.
- Clips de movimiento, audio u otros medios de entrada admitidos por las herramientas.

## Organización sugerida

Crea subcarpetas por tarea o lote, por ejemplo:

```text
inputs/
  personajes/
  movimiento/
  escenarios/
  lotes/
```

No es necesario adoptar esta estructura desde el inicio; son ejemplos.

## Importante

La carpeta se versiona para que exista en cada clon del repositorio, pero está pensada como espacio de trabajo local. Los archivos multimedia que coloques aquí no se excluyen automáticamente de Git: antes de hacer commit o push, verifica qué archivos estás agregando. No subas fotografías personales, videos privados ni material de terceros sin autorización. No guardar aquí secretos ni credenciales.

El pipeline deberá poder recibir rutas dentro de esta carpeta y generar sus resultados en las carpetas de salida del proyecto, sin modificar los originales.
