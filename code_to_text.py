import os
import argparse
import sys

# --- CONFIGURACIÓN DE EXCLUSIONES ---
# Añade o quita directorios y extensiones según tus necesidades.

DEFAULT_EXCLUDED_DIRS = {
    "node_modules",
    "venv",
    "__pycache__",
    ".git",
    ".vscode",
    ".idea",
    "dist",
    "build",
    "target",
    "migrations", # Común en Django
    ".next",
}

DEFAULT_EXCLUDED_EXTENSIONS = {
    ".pyc",
    ".log",
    ".DS_Store",
    ".env",
    ".svg",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".ico",
    ".lock", # por ejemplo, package-lock.json, poetry.lock
    ".db", # por ejemplo, db.sqlite3
    ".gitattributes",
    ".npmrc",
    ".prettierrc",
    ".md",
}

def generate_project_context(project_path, output_file, excluded_dirs, excluded_extensions):
    """
    Recorre un directorio de proyecto, extrae el contenido de los archivos relevantes
    y lo guarda en un único archivo de texto.

    Args:
        project_path (str): La ruta al directorio del proyecto.
        output_file (str): La ruta al archivo de salida .txt.
        excluded_dirs (set): Un conjunto de nombres de directorios a excluir.
        excluded_extensions (set): Un conjunto de extensiones de archivo a excluir.
    """
    if not os.path.isdir(project_path):
        print(f"Error: La ruta del proyecto '{project_path}' no existe o no es un directorio.", file=sys.stderr)
        sys.exit(1)

    print(f"Iniciando análisis del proyecto en: {project_path}")
    print(f"El resultado se guardará en: {output_file}")

    try:
        with open(output_file, "w", encoding="utf-8") as outfile:
            # os.walk es un generador que recorre el árbol de directorios
            for root, dirs, files in os.walk(project_path):
                # --- Poda de directorios ---
                # Modificamos 'dirs' en el lugar para que os.walk no entre en ellos.
                # Es mucho más eficiente que comprobar cada archivo dentro.
                dirs[:] = [d for d in dirs if d not in excluded_dirs]

                for filename in files:
                    # Comprobamos si la extensión del archivo está en la lista de exclusión
                    if any(filename.endswith(ext) for ext in excluded_extensions):
                        continue
                    
                    file_path = os.path.join(root, filename)
                    relative_path = os.path.relpath(file_path, project_path)

                    try:
                        with open(file_path, "r", encoding="utf-8", errors="ignore") as infile:
                            content = infile.read()
                        
                        # Escribimos la cabecera y el contenido en el archivo de salida
                        outfile.write(f"--- Fichero: {relative_path} ---\n")
                        outfile.write(content)
                        outfile.write("\n\n")

                    except Exception as e:
                        # Imprimimos un aviso si un archivo no se puede leer, pero continuamos
                        print(f"Aviso: No se pudo leer el archivo {file_path}. Error: {e}", file=sys.stderr)

        print("\n¡Proceso completado con éxito!")

    except IOError as e:
        print(f"Error: No se pudo escribir en el archivo de salida {output_file}. Error: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    """
    Función principal para parsear argumentos de la línea de comandos.
    """
    parser = argparse.ArgumentParser(
        description="Una herramienta para consolidar todo el código de un proyecto en un solo archivo de texto para contextualizar una IA.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    
    parser.add_argument("project_path", help="La ruta al directorio del proyecto que quieres analizar.")
    parser.add_argument("-o", "--output", default="project_context.txt", help="El nombre del archivo de salida. (Por defecto: project_context.txt)")
    parser.add_argument("-e", "--exclude-dirs", help="Una lista separada por comas de directorios adicionales a excluir.")
    parser.add_argument("-x", "--exclude-exts", help="Una lista separada por comas de extensiones de archivo adicionales a excluir.")

    args = parser.parse_args()

    # Combinar exclusiones por defecto con las proporcionadas por el usuario
    final_excluded_dirs = DEFAULT_EXCLUDED_DIRS.copy()
    if args.exclude_dirs:
        final_excluded_dirs.update(d.strip() for d in args.exclude_dirs.split(','))

    final_excluded_extensions = DEFAULT_EXCLUDED_EXTENSIONS.copy()
    if args.exclude_exts:
        # Asegurarse de que las extensiones empiecen con un punto
        exts = [f".{e.strip().lstrip('.')}" for e in args.exclude_exts.split(',')]
        final_excluded_extensions.update(exts)
    
    generate_project_context(args.project_path, args.output, final_excluded_dirs, final_excluded_extensions)

if __name__ == "__main__":
    main()
