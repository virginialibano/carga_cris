# DescargasCris

Ejecuta un SELECT guardado en un fichero `.sql` contra Oracle y descarga el resultado a un CSV.

## Uso
```bash
pip install -r requirements.txt
# define ORACLE_USER, ORACLE_PASSWORD y ORACLE_DSN (ver .env.example) como variables de entorno
python lanzar.py
```

`lanzar.py` vacía `salida/`, ejecuta `descargas_cris.py` (extrae el zip de `entrada/` y lanza los `.sql` de `sql/`)
y después `comparar.py` (limpia duplicados y filtra `PERSONA_ID` inexistentes). Se pueden lanzar por separado.
