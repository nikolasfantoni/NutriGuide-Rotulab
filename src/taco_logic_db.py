# taco_logic_db.py

import sqlite3
import pandas as pd
import numpy as np
from contextlib import contextmanager
import unicodedata

# Valores Diários de Referência
VDR_VALUES = {
    "Energia_kcal": 2000,
    "Carboidrato_g": 300,
    "Acucares_Totais_g": 100,
    "Acucares_Adicionados_g": 50,
    "Proteina_g": 75,
    "Lipideos_g": 55,
    "Saturados_g": 22,
    "Fibra_Alimentar_g": 25,
    "Sodio_mg": 2400
}

# Mapa de exibição (ordem/nomes que serão mostrados na tabela)
DISPLAY_MAP = [
    ("Valor energético", ("Energia_kcal", "kcal")),
    ("Carboidratos", ("Carboidrato_g", "g")),
    ("Açúcares Totais", ("Acucares_Totais_g", "g")),
    ("   Açúcares Adicionados", ("Acucares_Adicionados_g", "g")),
    ("Proteínas", ("Proteina_g", "g")),
    ("Gorduras totais", ("Lipideos_g", "g")),
    ("   Gorduras saturadas", ("Saturados_g", "g")),
    ("   Gorduras trans", (["g_18_1t", "g_18_2t"], "g")),
    ("Fibra alimentar", ("Fibra_Alimentar_g", "g")),
    ("Sódio", ("Sodio_mg", "mg"))
]

# Dicionário para "traduzir" nomes de colunas do CSV para nomes amigáveis
FRIENDLY_NAMES = {
    "Numero_do_Alimento": "ID",
    "Descricao_dos_alimentos": "Descrição do Alimento",
    "Umidade_perc": "Umidade (%)",
    "Energia_kcal": "Energia (kcal)",
    "Energia_kJ": "Energia (kJ)",
    "Proteina_g": "Proteínas (g)",
    "Lipideos_g": "Lipídeos (g)",
    "Colesterol_mg": "Colesterol (mg)",
    "Carboidrato_g": "Carboidratos (g)",
    "Acucares_Totais_g": "Açúcares totais (g)",
    "Acucares_Adicionados_g": "Açúcares adicionados (g)",
    "Fibra_Alimentar_g": "Fibra Alimentar (g)",
    "Fibra_Soluvel_g": "Fibra Solúvel (g)",
    "Cinzas_g": "Cinzas (g)",
    "Calcio_mg": "Cálcio (mg)",
    "Magnesio_mg": "Magnésio (mg)",
    "Manganes_mg": "Manganês (mg)",
    "Fosforo_mg": "Fósforo (mg)",
    "Ferro_mg": "Ferro (mg)",
    "Sodio_mg": "Sódio (mg)",
    "Potassio_mg": "Potássio (mg)",
    "Cobre_mg": "Cobre (mg)",
    "Zinco_mg": "Zinco (mg)",
    "Retinol_mcg": "Retinol (mcg)",
    "RE_mcg": "RE (mcg)",
    "RAE_mcg": "RAE (mcg)",
    "Tiamina_mg": "Tiamina (mg)",
    "Riboflavina_mg": "Riboflavina (mg)",
    "Piridoxina_mg": "Piridoxina (mg)",
    "Niacina_mg": "Niacina (mg)",
    "Vitamina_C_mg": "Vitamina C (mg)",
    "Saturados_g": "Saturados (g)",
    "Monoinsaturados_g": "Mono-insaturados (g)",
    "Poliinsaturados_g": "Poli-insaturados (g)",
    "g_12_0": "12:0 (g)", "g_14_0": "14:0 (g)", "g_16_0": "16:0 (g)",
    "g_18_0": "18:0 (g)", "g_20_0": "20:0 (g)", "g_22_0": "22:0 (g)",
    "g_24_0": "24:0 (g)", "g_14_1": "14:1 (g)", "g_16_1": "16:1 (g)",
    "g_18_1": "18:1 (g)", "g_20_1": "20:1 (g)", "g_18_2_n6": "18:2 n-6 (g)",
    "g_18_3_n3": "18:3 n-3 (g)", "g_20_4": "20:4 (g)", "g_20_5": "20:5 (g)",
    "g_22_5": "22:5 (g)", "g_22_6": "22:6 (g)", "g_18_1t": "18:1t (g)",
    "g_18_2t": "18:2t (g)", "Triptofano_g": "Triptofano (g)",
    "Treonina_g": "Treonina (g)", "Isoleucina_g": "Isoleucina (g)",
    "Leucina_g": "Leucina (g)", "Lisina_g": "Lisina (g)",
    "Metionina_g": "Metionina (g)", "Cistina_g": "Cistina (g)",
    "Fenilalanina_g": "Fenilalanina (g)", "Tirosina_g": "Tirosina (g)",
    "Valina_g": "Valina (g)", "Arginina_g": "Arginina (g)",
    "Histidina_g": "Histidina (g)", "Alanina_g": "Alanina (g)",
    "Acido_Aspartico_g": "Ácido Aspártico (g)",
    "Acido_Glutamico_g": "Ácido Glutâmico (g)", "Glicina_g": "Glicina (g)",
    "Prolina_g": "Prolina (g)", "Serina_g": "Serina (g)"
}

class TacoLogicDB:
    """
    Classe de backend que encapsula toda a lógica de negócios e manipulação
    de dados da tabela TACO usando SQLite.
    """
    def __init__(self, db_path='../data/taco_database.db'):
        self.db_path = db_path
        self.column_names = []
        self._load_column_info()
    
    @staticmethod
    def normalize_text(text):
        """Remove acentos e normaliza texto para busca."""
        if not text:
            return ""
        # Normaliza para NFD (separa caracteres base dos diacríticos)
        nfd = unicodedata.normalize('NFD', text)
        # Remove diacríticos (acentos) e converte para minúsculas
        return ''.join(char for char in nfd if unicodedata.category(char) != 'Mn').lower()

    @contextmanager
    def get_connection(self):
        """Context manager para conexões de banco de dados."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def _load_column_info(self):
        """Carrega informações sobre as colunas da tabela."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("PRAGMA table_info(alimentos)")
                self.column_names = [row[1] for row in cursor.fetchall()]
            print("✅ [Logic] Conectado ao banco de dados TACO.")
        except Exception as e:
            print(f"❌ [Logic] ERRO ao conectar ao banco: {e}")

    def get_suggestions(self, query, limit=7):
        """Busca sugestões de alimentos no banco de dados (ignora acentos)."""
        if len(query) < 2:
            return []
        
        try:
            # Normaliza a query de busca
            normalized_query = self.normalize_text(query)
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                # Busca todos os alimentos e filtra no Python para ignorar acentos
                cursor.execute("""
                    SELECT Descricao_dos_alimentos 
                    FROM alimentos 
                    ORDER BY Descricao_dos_alimentos
                """)
                
                results = []
                for row in cursor.fetchall():
                    food_name = row[0]
                    # Compara versões normalizadas
                    if normalized_query in self.normalize_text(food_name):
                        results.append(food_name)
                        if len(results) >= limit:
                            break
                
                return results
        except Exception as e:
            print(f"❌ [Logic] Erro ao buscar sugestões: {e}")
            return []

    def is_valid_food(self, food_name):
        """Valida se um alimento existe no banco."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM alimentos 
                    WHERE LOWER(Descricao_dos_alimentos) = LOWER(?)
                """, (food_name,))
                count = cursor.fetchone()[0]
                return count > 0
        except Exception as e:
            print(f"❌ [Logic] Erro ao validar alimento: {e}")
            return False

    def food_name_exists(self, food_name, exclude_food_id=None):
        """Valida duplicidade de nome (case/acento-insensitive)."""
        try:
            normalized_target = self.normalize_text(food_name)
            if not normalized_target:
                return False

            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT Numero_do_Alimento, Descricao_dos_alimentos
                    FROM alimentos
                """)
                rows = cursor.fetchall()

                for row in rows:
                    row_food_id = str(row[0]) if row[0] is not None else ''
                    row_name = row[1] if row[1] is not None else ''

                    if exclude_food_id is not None and row_food_id == str(exclude_food_id):
                        continue

                    if self.normalize_text(row_name) == normalized_target:
                        return True

                return False
        except Exception as e:
            print(f"❌ [Logic] Erro ao validar duplicidade de alimento: {e}")
            return False

    def get_food_details(self, food_name):
        """Busca todos os dados de um alimento."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT * 
                    FROM alimentos 
                    WHERE LOWER(Descricao_dos_alimentos) = LOWER(?)
                """, (food_name,))
                row = cursor.fetchone()
                if row:
                    result = {}
                    for key in row.keys():
                        value = row[key]
                        result[key] = '' if value == 'NA' or value is None else str(value)
                    return result
        except Exception as e:
            print(f"❌ [Logic] Erro ao buscar detalhes: {e}")
        return None

    def get_next_food_id(self):
        """Calcula o próximo ID disponível."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT MAX(CAST(Numero_do_Alimento AS INTEGER)) FROM alimentos")
                max_id = cursor.fetchone()[0]
                return int(max_id) + 1 if max_id else 1
        except Exception as e:
            print(f"❌ [Logic] Erro ao obter próximo ID: {e}")
            return 1

    def add_and_save_new_food(self, new_data_dict):
        """Adiciona um novo alimento ao banco."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                columns = ', '.join(new_data_dict.keys())
                placeholders = ', '.join(['?' for _ in new_data_dict])
                values = [v if v != '' else 'NA' for v in new_data_dict.values()]
                
                cursor.execute(f"""
                    INSERT INTO alimentos ({columns}) 
                    VALUES ({placeholders})
                """, values)
                conn.commit()
                return True
        except Exception as e:
            print(f"❌ [Logic] Erro ao adicionar alimento: {e}")
            return False

    def update_and_save_food(self, original_food_name, new_data_dict):
        """Atualiza um alimento existente."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                set_clause = ', '.join([f"{k} = ?" for k in new_data_dict.keys()])
                values = [v if v != '' else 'NA' for v in new_data_dict.values()]
                values.append(original_food_name)
                
                cursor.execute(f"""
                    UPDATE alimentos 
                    SET {set_clause} 
                    WHERE LOWER(Descricao_dos_alimentos) = LOWER(?)
                """, values)
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"❌ [Logic] Erro ao atualizar alimento: {e}")
            return False

    def delete_and_save_food(self, food_name):
        """Deleta um alimento do banco."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    DELETE FROM alimentos 
                    WHERE LOWER(Descricao_dos_alimentos) = LOWER(?)
                """, (food_name,))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"❌ [Logic] Erro ao deletar alimento: {e}")
            return False

    def delete_and_save_food_by_id(self, food_id):
        """Deleta um alimento pelo ID (mais confiável que por nome)."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    DELETE FROM alimentos
                    WHERE Numero_do_Alimento = ?
                """, (str(food_id),))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"❌ [Logic] Erro ao deletar alimento por ID: {e}")
            return False

    def calculate_totals(self, ingredients_list):
        """Calcula os totais de nutrientes para uma receita."""
        temp_nutrition_totals = {}
        total_recipe_weight = sum(item['quantity'] for item in ingredients_list)
        if total_recipe_weight == 0:
            total_recipe_weight = 1

        def parse_numeric_value(value_str):
            if value_str in ['Tr', 'NA', '', None, '-']:
                return 0.0
            try:
                return float(str(value_str).replace(',', '.'))
            except (ValueError, TypeError):
                return 0.0

        for item in ingredients_list:
            food_name = item.get('name', '')
            quantity_grams = float(item.get('quantity', 0))
            
            food_data = self.get_food_details(food_name)
            if not food_data:
                continue

            # Carboidrato disponível = carboidrato total - fibra alimentar
            carbo_total_100g = parse_numeric_value(food_data.get('Carboidrato_g'))
            fibra_total_100g = parse_numeric_value(food_data.get('Fibra_Alimentar_g'))
            carbo_disponivel_100g = max(0.0, carbo_total_100g - fibra_total_100g)
            carbo_disponivel_proporcional = (carbo_disponivel_100g / 100.0) * quantity_grams
            temp_nutrition_totals['Carboidrato_g'] = temp_nutrition_totals.get('Carboidrato_g', 0) + carbo_disponivel_proporcional
                
            for nutrient_name, value_str in food_data.items():
                if nutrient_name in ['Numero_do_Alimento', 'Descricao_dos_alimentos']:
                    continue
                if nutrient_name == 'Carboidrato_g':
                    continue
                
                # Convert value to float
                try:
                    if value_str in ['Tr', 'NA', '', None]:
                        value = 0.000001
                    else:
                        value = float(value_str)
                except (ValueError, TypeError):
                    value = 0
                
                if value > 0:
                    proportional_value = (value / 100.0) * quantity_grams
                    temp_nutrition_totals[nutrient_name] = temp_nutrition_totals.get(nutrient_name, 0) + proportional_value

        # Monta a lista de nutrientes obrigatórios
        final_results_list = []
        for name, (keys, unit) in DISPLAY_MAP:
            keys_list = [keys] if isinstance(keys, str) else keys
            total_value = sum(temp_nutrition_totals.get(key, 0) for key in keys_list)
            vdr_key = keys_list[0]
            vdr = VDR_VALUES.get(vdr_key)
            value_per_100g = (total_value / total_recipe_weight) * 100
            percent_vd = ((value_per_100g / vdr) * 100) if vdr and vdr > 0 else 0
            
            final_results_list.append({
                "name": name, "unit": unit, "value_100g": value_per_100g,
                "vd_100g": percent_vd, "has_vdr": vdr is not None
            })
            
        # Monta a lista de TODOS os nutrientes (preservando a ordem)
        all_nutrients_list = []
        for key in self.column_names:
            if key in ['Numero_do_Alimento', 'Descricao_dos_alimentos']:
                continue
                
            total_value = temp_nutrition_totals.get(key, 0)
            if total_value > 0:
                value_per_100g = (total_value / total_recipe_weight) * 100
                
                unit = "g"
                if "_mg" in key: unit = "mg"
                elif "_mcg" in key: unit = "mcg"
                elif "_kcal" in key: unit = "kcal"
                elif "_kJ" in key: unit = "kJ"

                all_nutrients_list.append({
                    "name": FRIENDLY_NAMES.get(key, key),
                    "unit": unit,
                    "value_100g": value_per_100g
                })
        
        return {
            "total_weight": total_recipe_weight,
            "mandatory_nutrients": final_results_list,
            "all_nutrients": all_nutrients_list
        }

    def get_all_foods(self):
        """Retorna todos os alimentos do banco."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM alimentos ORDER BY Descricao_dos_alimentos")
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            print(f"❌ [Logic] Erro ao listar alimentos: {e}")
            return []
