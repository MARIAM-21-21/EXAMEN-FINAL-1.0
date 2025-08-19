# Importaciones necesarias
import pyodbc 
import json
import re

# Clase para limpiar y corregir nombres de estudiantes
class LimpiadorNombres:

    def limpiar_nombre(self, nombre_original):
# Método para limpiar y corregir nombres
        nombre_limpio = nombre_original
        
# 1. Eliminar caracteres especiales al inicio y final
        nombre_limpio = re.sub(r'^[^a-zA-Z0-9\s]+', '', nombre_limpio)
        nombre_limpio = re.sub(r'[^a-zA-Z0-9\s]+$', '', nombre_limpio)
        
# 2. Reemplazar números por letras
        reemplazos = {
            '0': 'A', '1': 'I', '2': 'Z', '3': 'E', '4': 'A',
            '5': 'S', '6': 'G', '7': 'T', '8': 'B', '9': 'G'
        }
        
        for numero, letra in reemplazos.items():
            if numero in nombre_limpio:
                nombre_limpio = nombre_limpio.replace(numero, letra)
        
# 3. Reemplazar @ por A
        if '@' in nombre_limpio:
            nombre_limpio = nombre_limpio.replace('@', 'A')
        
# 4. Normalizar espacios
        nombre_limpio = re.sub(r'\s+', ' ', nombre_limpio)
        
# 5. Capitalizar correctamente
        nombre_limpio = nombre_limpio.title()
        
# 6. Eliminar espacios al inicio y final
        nombre_limpio = nombre_limpio.strip()
        
        return nombre_limpio

class LectorJSON:
# Clase para procesar el archivo JSON de estudiantes"""
    
    def __init__(self, archivo_json):
# Constructor de la clase
        self.__archivo_json = archivo_json
        self.__estudiantes = []
        self.__cargar_estudiantes()
    
    def __cargar_estudiantes(self):
# Método privado para cargar los estudiantes desde el JSON
        try:
            with open(self.__archivo_json, 'r', encoding='utf-8') as archivo:
                datos = json.load(archivo)
                self.__estudiantes = datos.get('estudiantes', [])
        except FileNotFoundError:
            print(f"Error: No se encontró el archivo {self.__archivo_json}")
        except json.JSONDecodeError:
            print(f"Error: El archivo {self.__archivo_json} no es un JSON válido")
        except Exception as e:
            print(f"Error inesperado al cargar el archivo: {e}")
    
    def mostrar_estudiantes(self):
# Método para mostrar toda la información de los estudiantes
        print("=== LISTA COMPLETA DE ESTUDIANTES ===")
        for estudiante in self.__estudiantes:
            print(f"Nombre: {estudiante['nombre']}")
            print(f"Apellido: {estudiante['apellido']}")
            print(f"Base de datos: {estudiante['bd']}")
            print(f"Consecutivo: {estudiante['consecutivo']}")
            print(f"Misión: {estudiante['mision']}")
            print("-" * 50)
    
    def filtrar_por_nombre(self, nombre_buscar):
        """Método para filtrar un estudiante por nombre y extraer información"""
        nombre_buscar = nombre_buscar.upper().strip()
        
        for estudiante in self.__estudiantes:
            nombre_estudiante = estudiante['nombre'].upper().strip()
            if nombre_buscar in nombre_estudiante:
                print(f"=== ESTUDIANTE ENCONTRADO ===")
                print(f"Base de datos: {estudiante['bd']}")
                print(f"Consecutivo: {estudiante['consecutivo']}")
                print(f"Misión: {estudiante['mision']}")
                
# Limpiar y corregir el nombre
                limpiador = LimpiadorNombres()
                nombre_limpio = limpiador.limpiar_nombre(estudiante['nombre'])
                apellido_limpio = limpiador.limpiar_nombre(estudiante['apellido'])
                
                print(f"\n=== NOMBRE EN EL ARCHIVO (TAL COMO ESTÁ) ===")
                print(f"Nombre en archivo: '{estudiante['nombre']}'")
                print(f"Apellido en archivo: '{estudiante['apellido']}'")
                
                print(f"\n=== NOMBRE LIMPIO Y CORREGIDO ===")
                print(f"Nombre corregido: '{nombre_limpio}'")
                print(f"Apellido corregido: '{apellido_limpio}'")
                
# Aplicar operación matemática f(n)=(n(mod42))+1
                consecutivo = estudiante['consecutivo']
                pk = (consecutivo % 42) + 1
                print(f"\nPK calculado: {pk}")
                
                return {
                    'nombre': estudiante['nombre'],
                    'apellido': estudiante['apellido'],
                    'nombre_limpio': nombre_limpio,
                    'apellido_limpio': apellido_limpio,
                    'bd': estudiante['bd'],
                    'consecutivo': consecutivo,
                    'pk': pk
                }
        
        return None

# Clase para manejar consultas a la base de datos
class ConsultaBD:
    
# Constructor de la clase
    def __init__(self, server, database):
        
        self.__server = server
        self.__database = database
        self.__conexion = None
    
    def conectar(self):
# Método para conectar a la base de datos
        try:
            cadena_conexion = f"DRIVER={{SQL Server}};SERVER={self.__server};DATABASE={self.__database};Trusted_Connection=yes;"
            self.__conexion = pyodbc.connect(cadena_conexion)
            print(f"Conexión exitosa a {self.__database}")
            return True
        except Exception as e:
            print(f"Error al conectar a la base de datos: {e}")
            return False
    
    def consultar_frase(self, pk):
# Método para consultar la frase en la base de datos
        if not self.__conexion:
            print("No hay conexión a la base de datos")
            return None
        
        try:
            cursor = self.__conexion.cursor()
            query = "SELECT mensaje, mision_1, mision_2, mision_3 FROM estudiante WHERE id = ?"
            cursor.execute(query, (pk,))
            resultado = cursor.fetchone()
            
            if resultado:
                return {
                    'mensaje': resultado[0],
                    'mision_1': resultado[1],
                    'mision_2': resultado[2],
                    'mision_3': resultado[3]
                }
            else:
                print(f"No se encontró registro con ID: {pk}")
                return None
                
        except Exception as e:
            print(f"Error en la consulta: {e}")
            return None
        finally:
            if cursor:
                cursor.close()
    
    def cerrar_conexion(self):
# Método para cerrar la conexión
        if self.__conexion:
            self.__conexion.close()
            print("Conexión cerrada")
# Clase para resolver las misiones del acertijo
class Mision:

# Constructor de la clase  
    def __init__(self, frase, mision_1, mision_2, mision_3):

        self.__frase_original = frase
        self.__mision_1 = mision_1
        self.__mision_2 = mision_2
        self.__mision_3 = mision_3
        self.__frase_corregida = frase

# Resolver la primera misión  
    def resolver_mision_1(self):

        frase_actual = self.__frase_corregida
        
        if "Eliminar espacios al inicio" in self.__mision_1:
            frase_actual = frase_actual.lstrip()
        
        elif "Eliminar caracteres especiales al inicio y al final" in self.__mision_1:
            # Eliminar caracteres especiales al inicio y final
            frase_actual = re.sub(r'^[^a-zA-Z0-9\s]+', '', frase_actual)
            frase_actual = re.sub(r'[^a-zA-Z0-9\s]+$', '', frase_actual)
        
        elif "Normalizar espacios dobles" in self.__mision_1:
            frase_actual = re.sub(r'\s+', ' ', frase_actual)
        
        elif "Reemplazar guiones por espacios" in self.__mision_1:
            frase_actual = frase_actual.replace('-', ' ')
        
        self.__frase_corregida = frase_actual
        return frase_actual
    
    def resolver_mision_2(self):
        """Resolver la segunda misión"""
        frase_actual = self.__frase_corregida
        
        if "Reemplazar los guiones por espacios" in self.__mision_2:
            frase_actual = frase_actual.replace('-', ' ')

        
        elif "Corregir la capitalización del título" in self.__mision_2:
# Capitalizar primera letra de cada palabra
            frase_actual = frase_actual.title()

        
        elif "Capitalizar la primera letra" in self.__mision_2:
            frase_actual = frase_actual.capitalize()

        
        self.__frase_corregida = frase_actual
        return frase_actual
    
    def resolver_mision_3(self):
#Resolver la tercera misión
        frase_actual = self.__frase_corregida
        
        if "Eliminar caracteres especiales al final" in self.__mision_3:
# Eliminar caracteres especiales al final
            frase_actual = re.sub(r'[^a-zA-Z0-9\s]+$', '', frase_actual)

        
        elif "Verificar el punto final" in self.__mision_3:
            if not frase_actual.endswith('.'):
                frase_actual = frase_actual.rstrip() + '.'

        
        self.__frase_corregida = frase_actual
        return frase_actual
    
    def resolver_todas_misiones(self):
# Resolver todas las misiones en secuencia
        print(f"\n=== RESOLVIENDO MISIONES ===")
        print(f"Frase original: '{self.__frase_original}'")
        print(f"Misión 1: {self.__mision_1}")
        print(f"Misión 2: {self.__mision_2}")
        print(f"Misión 3: {self.__mision_3}")
        
        self.resolver_mision_1()
        self.resolver_mision_2()
        self.resolver_mision_3()
        
        print(f"\nFrase corregida: '{self.__frase_corregida}'")
        
        return self.__frase_corregida

# Clase para manejar el menú principal del programa
class MenuPrincipal:

# Constructor de la clase  
    def __init__(self, lector):

        self.__lector = lector
        self.__estudiante_encontrado = None
    
    def mostrar_menu(self):
#Método para mostrar el menú principal
        print("\n" + "="*60)
        print("           MENÚ PRINCIPAL - EXAMEN FINAL")
        print("="*60)
        print("1. Lista Completa de Estudiantes")
        print("2. Buscar a la Estudiante Mariam Blanco")
        print("3. Consultar Base de Datos")
        print("4. Salir")
        print("="*60)
    
    def opcion_lista_estudiantes(self):
# Método para la opción 1: Mostrar lista completa de estudiantes
        print("\n" + "="*60)
        print("OPCIÓN 1: LISTA COMPLETA DE ESTUDIANTES")
        print("="*60)
        self.__lector.mostrar_estudiantes()
        input("\nPresiona Enter para continuar...")
    
    def opcion_buscar_mariam(self):
# Método para la opción 2: Buscar a Mariam Blanco
        print("\n" + "="*60)
        print("OPCIÓN 2: BUSCAR A LA ESTUDIANTE MARIAM BLANCO")
        print("="*60)
        
# Buscar por diferentes variaciones del nombre
        nombres_buscar = ["MARIAM", "M@R1@M", "M@R1@M FR@NC1NY"]
        self.__estudiante_encontrado = None
        
        for nombre in nombres_buscar:
            self.__estudiante_encontrado = self.__lector.filtrar_por_nombre(nombre)
            if self.__estudiante_encontrado:
                break
        
        if not self.__estudiante_encontrado:
            print("No se pudo encontrar el estudiante Mariam Blanco")
        
        input("\nPresiona Enter para continuar...")
    
    def opcion_consultar_bd(self):
# Método para la opción 3: Consultar base de datos
        print("\n" + "="*60)
        print("OPCIÓN 3: CONSULTAR BASE DE DATOS")
        print("="*60)
        
        if not self.__estudiante_encontrado:
            print("Primero debes buscar a Mariam Blanco (Opción 2)")
            input("\nPresiona Enter para continuar...")
            return
        
        try:
            consulta_bd = ConsultaBD('MARIAM\\SQLEXPRESS', 'ExamenFinal')
            
            if consulta_bd.conectar():
                pk = self.__estudiante_encontrado['pk']
                resultado_bd = consulta_bd.consultar_frase(pk)
                
                if resultado_bd:
                    print(f"Frase encontrada: {resultado_bd['mensaje']}")
                    print(f"Misión 1: {resultado_bd['mision_1']}")
                    print(f"Misión 2: {resultado_bd['mision_2']}")
                    print(f"Misión 3: {resultado_bd['mision_3']}")
                    
                    # Resolver el acertijo
                    print("\n" + "="*60)
                    print("RESOLVIENDO ACERTIJO")
                    print("="*60)
                    
                    mision = Mision(
                        resultado_bd['mensaje'],
                        resultado_bd['mision_1'],
                        resultado_bd['mision_2'],
                        resultado_bd['mision_3']
                    )
                    
                    frase_final = mision.resolver_todas_misiones()
                    
                    print(f"\n" + "="*60)
                    print("RESULTADO FINAL")
                    print("="*60)
                    print(f"Frase original: '{resultado_bd['mensaje']}'")
                    print(f"Frase corregida: '{frase_final}'")
                    
                else:
                    print("No se pudo obtener la frase de la base de datos")
                
                consulta_bd.cerrar_conexion()
            else:
                print("No se pudo conectar a la base de datos")
        
        except ValueError as ve:
            print(f"Error de valor: {ve}")
        except Exception as e:
            print(f"Error inesperado: {e}")
        
        input("\nPresiona Enter para continuar...")
    
    def ejecutar(self):
# Método principal para ejecutar el menú
        while True:
            self.mostrar_menu()
            opcion = input("Selecciona una opción (1-4): ").strip()
            
            if opcion == "1":
                self.opcion_lista_estudiantes()
            
            elif opcion == "2":
                self.opcion_buscar_mariam()
            
            elif opcion == "3":
                self.opcion_consultar_bd()
            
            elif opcion == "4":
                print("\n" + "="*60)
                print("¡GRACIAS POR USAR EL PROGRAMA!")
                print("="*60)
                break
            
            else:
                print("\nOpción no válida. Por favor, selecciona 1, 2, 3 o 4.")
                input("Presiona Enter para continuar...")

def main():
# Función principal del programa"""
    print("=== PROGRAMA EXAMEN FINAL - MARIAM BLANCO ===")
    
    try:
# Crear instancia de LectorJSON y procesar archivo
        lector = LectorJSON('archivo1.json')
        
# Crear y ejecutar el menú principal
        menu = MenuPrincipal(lector)
        menu.ejecutar()
    
    except Exception as e:
        print(f"Error inesperado en el programa principal: {e}")
        input("Presiona Enter para continuar...")

if __name__ == "__main__":
    main()