import tkinter as tk
from tkinter import messagebox, filedialog
import graphviz
import os

# --------------------------- (paleta y demás constantes) ---------------------------
COLOR_PRIMARIO = '#00BBD4'  # Color principal para elementos de UI/Grafo
COLOR_FONDO = '#1A1A2E'
COLOR_EXITO = '#2ECC71'
COLOR_ACCION = '#00BBD4'

class LogicaAFD:
    def __init__(self):
        self.max_estados = 30
        self.estados_disponibles = [f'q{i}' for i in range(self.max_estados)]

        self.config_afd = {
            'estados_usados': [],
            'alfabeto': set(),
            'estado_inicial': None,
            'estados_finales': set(),
            'transiciones': {}
        }
        self.transiciones_manuales = {}

    def actualizar_estados(self, num_estados):
        try:
            num = int(num_estados)
            if 1 <= num <= self.max_estados:
                self.config_afd['estados_usados'] = self.estados_disponibles[:num]
                return True
            else:
                messagebox.showerror("Error", f"El número de estados debe estar entre 1 y {self.max_estados}.")
                return False
        except ValueError:
            messagebox.showerror("Error", "El número de estados debe ser un entero válido.")
            return False

    def validar_y_añadir_transicion(self, origen, simbolo, destino, alfabeto_str):
        simbolo = simbolo.strip()
        alfabeto_str = alfabeto_str.replace(' ', '')
        alfabeto_definido = set(s for s in alfabeto_str.split(',') if s)

        if not (origen and simbolo and destino):
            return False, "Por favor, complete Origen, Símbolo y Destino."

        if len(simbolo) != 1 or ',' in simbolo:
            return False, "El símbolo debe ser un único carácter (sin comas)."

        if simbolo not in alfabeto_definido:
            return False, f"El símbolo '{simbolo}' no está en el Alfabeto definido."

        clave = (origen, simbolo)

        if clave in self.config_afd['transiciones']:
            if not messagebox.askyesno("Confirmar Sobreescritura",
                                       f"La transición δ({origen}, '{simbolo}') ya existe ({self.config_afd['transiciones'][clave]}). ¿Desea sobrescribirla con '{destino}'?"):
                return False, "Sobreescritura cancelada."

        self.config_afd['transiciones'][clave] = destino
        self.transiciones_manuales[clave] = destino
        return True, f"Transición añadida/actualizada manualmente: δ({origen}, '{simbolo}') = {destino}"

    def eliminar_transicion_manual(self, clave):
        if clave in self.config_afd['transiciones']:
            del self.config_afd['transiciones'][clave]
            if clave in self.transiciones_manuales:
                del self.transiciones_manuales[clave]
            return True, "Transición eliminada manualmente."
        return False, "La transición no se encontró para eliminar."

    def cargar_lote(self, texto_lote, alfabeto_str):
        texto_lote = texto_lote.strip()
        if not texto_lote:
            return 0, "El campo de carga por lote está vacío."

        lineas = texto_lote.split('\n')
        transiciones_nuevas = {}
        errores = []
        estados_usados = set(self.config_afd['estados_usados'])

        alfabeto_str = alfabeto_str.replace(' ', '')
        alfabeto_definido = set(s for s in alfabeto_str.split(',') if s)

        if not alfabeto_definido:
            return 0, "Debe definir un Alfabeto (Σ) antes de cargar transiciones por lote."

        for i, linea in enumerate(lineas):
            linea_limpia = linea.strip()
            if not linea_limpia:
                continue

            partes = [p.strip() for p in linea_limpia.split(',')]
            if len(partes) != 3:
                errores.append(f"Línea {i+1} ('{linea_limpia}'): Formato inválido. Use: origen,símbolo,destino.")
                continue

            origen, simbolo, destino = partes
            clave = (origen, simbolo)

            if origen not in estados_usados or destino not in estados_usados:
                errores.append(f"Línea {i+1}: Estado '{origen}' o '{destino}' inválido. Asegúrese de que estén en Q.")
                continue

            if simbolo not in alfabeto_definido:
                errores.append(f"Línea {i+1}: Símbolo '{simbolo}' inválido. Asegúrese de que esté en el Alfabeto (Σ).")
                continue

            transiciones_nuevas[clave] = destino

        if errores:
            messagebox.showerror("Error de Carga por Lote", "Se encontraron errores:\n" + "\n".join(errores))
            return 0, f"Errores en la carga de lote. {len(errores)} líneas fallaron."
        else:
            self.config_afd['transiciones'].update(transiciones_nuevas)
            return len(transiciones_nuevas), "¡Carga por Lote Exitosa!"

    def validar_configuracion_final(self, estado_inicial, estados_finales_str, alfabeto_str):
        estados = self.config_afd['estados_usados']
        transiciones = self.config_afd['transiciones']

        alfabeto_str = alfabeto_str.replace(' ', '')
        alfabeto = set(s for s in alfabeto_str.split(',') if s)

        if not estados:
            messagebox.showwarning("Validación", "Debe seleccionar al menos un estado.")
            return False

        if not estado_inicial or estado_inicial not in estados:
            messagebox.showwarning("Validación", "Debe definir un Estado Inicial válido.")
            return False

        if not alfabeto:
            messagebox.showwarning("Validación", "Debe definir un Alfabeto (Σ) válido (al menos un símbolo).")
            return False

        for estado in estados:
            for simbolo in alfabeto:
                if (estado, simbolo) not in transiciones:
                    messagebox.showwarning("Validación de AFD", f"Falta la transición δ({estado}, '{simbolo}'). Todos los estados deben tener una transición definida para cada símbolo del alfabeto.")
                    return False

        simbolos_trans = set(s for _, s in transiciones.keys())
        if not simbolos_trans.issubset(alfabeto):
            simbolos_no_en_alfabeto = simbolos_trans.difference(alfabeto)
            messagebox.showwarning("Validación", f"Error: Los símbolos de transición ({', '.join(simbolos_no_en_alfabeto)}) NO están definidos en su Alfabeto (Σ).")
            return False

        self.config_afd['alfabeto'] = alfabeto
        self.config_afd['estado_inicial'] = estado_inicial
        finales_str = estados_finales_str.replace(' ', '')
        self.config_afd['estados_finales'] = set(s for s in finales_str.split(',') if s if s in estados)

        return True

    def generar_grafo(self):
        """
        Construye y configura el objeto Digraph de Graphviz para representar el AFD.
        Ajustes pensados para obtener líneas de retorno más limpias sin bloquear la UI.
        """
        config = self.config_afd

        # Uso del motor 'dot' por ser rápido y estable para diagramas con jerarquía.
        # (evita bloqueos largos en gráficos grandes)
        dot = graphviz.Digraph(
            comment='Autómata Finito Determinista (AFD)',
            engine='dot',
            graph_attr={
                'rankdir': 'LR',          # left -> right
                'bgcolor': 'white',
                'label': 'AUTOMATA FINITO DETERMINISTA',
                'labelloc': 't',
                'fontname': 'Helvetica Bold',
                'fontsize': '14',
                'dpi': '150',            # menos DPI para render más rápido (aumenta si quieres más resolución)
                'splines': 'true',       # curvas
                'overlap': 'false',      # evitar solapamiento
                'nodesep': '0.8',
                'ranksep': '0.8',
                'sep': '+0.2'
            },
            node_attr={'fontname': 'Helvetica', 'fontsize': '10'},
            edge_attr={'fontname': 'Helvetica', 'fontsize': '10'}
        )

        # Nodo invisible de inicio
        dot.attr('node', shape='none', label='')
        dot.node('start_node')

        # Crear nodos
        dot.attr('node', shape='circle', style='filled', fillcolor='#e0f7fa')
        for estado in config['estados_usados']:
            shape = 'doublecircle' if estado in config['estados_finales'] else 'circle'
            color = '#007bff' if estado == config['estado_inicial'] else '#343a40'
            dot.node(estado, label=estado, shape=shape, color=color, fontcolor=color, style='solid,filled', fillcolor='white')

        # Flecha de inicio
        if config['estado_inicial']:
            dot.edge('start_node', config['estado_inicial'], label='', style='bold', color=COLOR_EXITO)

        # Agrupación de transiciones para compactar labels
        transiciones_agrupadas = {}
        for (origen, simbolo), destino in config['transiciones'].items():
            clave_edge = (origen, destino)
            transiciones_agrupadas.setdefault(clave_edge, []).append(simbolo)

        estados_list = config['estados_usados']
        index_map = {s: i for i, s in enumerate(estados_list)}

        base_edge_attrs = {
            'color': '#6c757d',
            'penwidth': '1.2',
            'arrowsize': '0.9',
        }

        for (origen, destino), simbolos in transiciones_agrupadas.items():
            label = ", ".join(sorted(simbolos))

            # calcula distancia para minlen (intenta expandir aristas largas)
            if origen in index_map and destino in index_map:
                distancia = abs(index_map[origen] - index_map[destino])
                minlen_val = str(max(1, distancia))
            else:
                minlen_val = '1'

            edge_attrs = base_edge_attrs.copy()
            edge_attrs['minlen'] = minlen_val

            # Si es una transición hacia un estado con índice menor (retorno), relajar la constraint
            try:
                idx_origen = int(origen[1:])
                idx_dest = int(destino[1:])
                if idx_dest < idx_origen:
                    edge_attrs['constraint'] = 'false'   # permite dibujar la curva libremente
                    edge_attrs['color'] = 'gray50'
                    # opcional: darle un slight curvature hint usando 'minlen' mayor
                    edge_attrs['minlen'] = str(max(2, int(edge_attrs['minlen'])))
            except Exception:
                # si los nombres no siguen qN, no rompemos nada
                pass

            dot.edge(origen, destino, label=label, **edge_attrs)

        return dot
