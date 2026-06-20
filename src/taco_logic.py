# taco_logic.py

import pandas as pd
import numpy as np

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

class TacoLogic:
    """
    Classe de backend que encapsula toda a lógica de negócios e manipulação
    de dados da tabela TACO.
    """
    def __init__(self, csv_path='taco_data.csv'):
        self.taco_df = None
        self.taco_df_cleaned_for_calc = None
        self.all_food_names_original_case = []
        self.all_food_names_lower = set()
        self.csv_path = csv_path
        self._load_and_clean_data(self.csv_path)

    def _load_and_clean_data(self, csv_path):
        """Carrega o CSV, limpa os dados e cria uma cópia otimizada para cálculos."""
        try:
            self.taco_df = pd.read_csv(csv_path, decimal='.') 
            self.taco_df['Descricao_dos_alimentos'] = self.taco_df['Descricao_dos_alimentos'].str.strip()
            self.taco_df.fillna('NA', inplace=True) 
            
            self.taco_df_cleaned_for_calc = self.taco_df.copy()
            self.taco_df_cleaned_for_calc.replace(['Tr', 'NA'], 0.000001, inplace=True)
            for col in self.taco_df_cleaned_for_calc.columns[2:]:
                self.taco_df_cleaned_for_calc[col] = pd.to_numeric(self.taco_df_cleaned_for_calc[col], errors='coerce').fillna(0)
            
            self.taco_df_cleaned_for_calc['Descricao_lower'] = self.taco_df_cleaned_for_calc['Descricao_dos_alimentos'].str.lower()
            self.taco_df_cleaned_for_calc.set_index('Descricao_lower', inplace=True)
            
            self.all_food_names_original_case = self.taco_df['Descricao_dos_alimentos'].tolist()
            self.all_food_names_lower = set(name.lower() for name in self.all_food_names_original_case)
            
            print("✅ [Logic] Base TACO carregada, limpa e indexada.")
        except FileNotFoundError:
            print(f"❌ [Logic] ERRO: Arquivo '{csv_path}' não encontrado!")

    def get_suggestions(self, query, limit=7):
        """Busca em uma lista Python (rápido) em vez do DataFrame."""
        if self.taco_df is None or len(query) < 2:
            return []
        query_lower = query.lower()
        suggestions = [
            name for name in self.all_food_names_original_case 
            if query_lower in name.lower()
        ]
        return suggestions[:limit]

    def is_valid_food(self, food_name):
        """Valida usando um 'set' (hash set) que é instantâneo."""
        return food_name.lower() in self.all_food_names_lower

    def get_food_details(self, food_name):
        """Busca todos os dados "brutos" de um alimento para a janela de edição."""
        if self.taco_df is None: return None
        try:
            food_data = self.taco_df.loc[self.taco_df['Descricao_dos_alimentos'].str.lower() == food_name.lower()]
            if not food_data.empty:
                return food_data.iloc[0].replace('NA', '').to_dict()
        except KeyError:
            return None
        return None

    def get_next_food_id(self):
        """Calcula o próximo ID numérico disponível para um novo ingrediente."""
        if self.taco_df is None: return 1
        ids = pd.to_numeric(self.taco_df['Numero_do_Alimento'], errors='coerce').fillna(0)
        return int(ids.max() + 1)

    def add_and_save_new_food(self, new_data_dict):
        """Adiciona uma nova linha ao DataFrame e salva o CSV."""
        if self.taco_df is None: return False
        try:
            new_row = pd.DataFrame([new_data_dict])
            self.taco_df = pd.concat([self.taco_df, new_row], ignore_index=True)
            self.taco_df.to_csv(self.csv_path, index=False, decimal='.')
            self._load_and_clean_data(self.csv_path) # Recarrega os dados
            return True
        except Exception as e:
            print(f"❌ [Logic] ERRO ao salvar novo alimento: {e}")
            return False

    def update_and_save_food(self, original_food_name, new_data_dict):
        """Atualiza uma linha existente e salva o CSV."""
        if self.taco_df is None: return False
        index = self.taco_df[self.taco_df['Descricao_dos_alimentos'].str.lower() == original_food_name.lower()].index
        if not index.empty:
            idx = index[0]
            for key, value in new_data_dict.items():
                if value.strip() == '': value = 'NA'
                self.taco_df.loc[idx, key] = value
            try:
                self.taco_df.to_csv(self.csv_path, index=False, decimal='.')
                self._load_and_clean_data(self.csv_path)
                return True
            except Exception as e:
                print(f"❌ [Logic] ERRO ao salvar o CSV: {e}")
                return False
        return False

    def delete_and_save_food(self, food_name):
        """Deleta uma linha do DataFrame pelo nome e salva o arquivo CSV."""
        if self.taco_df is None: return False
        index = self.taco_df[self.taco_df['Descricao_dos_alimentos'].str.lower() == food_name.lower()].index
        if not index.empty:
            try:
                self.taco_df.drop(index, inplace=True)
                self.taco_df.to_csv(self.csv_path, index=False, decimal='.')
                self._load_and_clean_data(self.csv_path)
                return True
            except Exception as e:
                print(f"❌ [Logic] ERRO ao deletar o alimento: {e}")
                return False
        return False

    def calculate_totals(self, ingredients_list):
        """
        Calcula os totais de nutrientes e retorna um dicionário com 
        os nutrientes obrigatórios E todos os nutrientes (em ordem).
        """
        if self.taco_df_cleaned_for_calc is None:
            return {} 

        temp_nutrition_totals = {}
        total_recipe_weight = sum(item['quantity'] for item in ingredients_list)
        if total_recipe_weight == 0:
            total_recipe_weight = 1

        for item in ingredients_list:
            food_name = item.get('name', '')
            quantity_grams = float(item.get('quantity', 0))
            
            try:
                food_data = self.taco_df_cleaned_for_calc.loc[food_name.lower()]
            except KeyError:
                continue 
                
            for nutrient_name, value_per_100g in food_data.items():
                if nutrient_name in ['Numero_do_Alimento', 'Descricao_dos_alimentos']:
                    continue
                if pd.notna(value_per_100g) and value_per_100g > 0:
                    proportional_value = (value_per_100g / 100.0) * quantity_grams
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
            
        # (CORREÇÃO) Monta a LISTA de TODOS os nutrientes (preservando a ordem)
        all_nutrients_list = []
        # Usa as colunas do DF limpo como base para a ordem
        for key in self.taco_df_cleaned_for_calc.columns:
            if key in ['Numero_do_Alimento', 'Descricao_dos_alimentos', 'Descricao_lower']:
                continue
                
            total_value = temp_nutrition_totals.get(key, 0)
            if total_value > 0: # Só adiciona à lista completa se for encontrado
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
        
        # Retorna o DICIONÁRIO que o app_kivy.py espera
        return {
            "total_weight": total_recipe_weight,
            "mandatory_nutrients": final_results_list,
            "all_nutrients": all_nutrients_list # Retorna a lista ordenada
        }