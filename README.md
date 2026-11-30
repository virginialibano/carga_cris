# DescargasCris

Ejecuta un SELECT guardado en un fichero `.sql` contra Oracle y descarga el resultado a un CSV.

## Uso
```bash
pip install -r requirements.txt
# define ORACLE_USER, ORACLE_PASSWORD y ORACLE_DSN (ver .env.example) como variables de entorno
python descargas_cris.py sql/ejemplo.sql -o salida/resultado.csv
```
