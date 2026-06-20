# app_kivy.py

# --- Configuração Inicial ---
from kivy.config import Config
Config.set('graphics', 'window_state', 'maximized')

# --- Importações Padrão ---
from kivy.app import App
from functools import partial
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

# --- Importações Kivy/KivyMD ---
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout # Importa o BoxLayout padrão
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton, MDIconButton, MDFlatButton, MDFloatingActionButton
from kivymd.uix.scrollview import MDScrollView
from kivymd import fonts_path
from kivymd.uix.datatables import MDDataTable
from kivy.metrics import dp
from kivymd.toast import toast
from kivy.uix.modalview import ModalView
from kivymd.uix.dialog import MDDialog
from kivy.uix.image import Image
from kivymd.uix.tooltip import MDTooltip 

# --- Importação da Lógica ---
from taco_logic import TacoLogic, VDR_VALUES, FRIENDLY_NAMES 

# --- FUNÇÃO DE CAMINHO DE RECURSO ---
def resource_path(filename):
    """Retorna o caminho do arquivo ao lado do EXE compilado."""
    if hasattr(sys, "_MEIPASS"):
        # PyInstaller, mas deixamos mesmo assim caso use
        base_path = sys._MEIPASS
    elif getattr(sys, 'frozen', False):
        # Nuitka
        base_path = os.path.dirname(sys.executable)
    else:
        # Modo normal (rodando pelo Python)
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, filename)

# --- CAMINHOS E CONSTANTES ---
CSV_FILE_PATH = resource_path('taco_data.csv')
LOGO_FILE_PATH = resource_path('logo_rotulab.png')
ROBOTO_MONO_PATH = os.path.join(fonts_path, "RobotoMono-Regular.ttf")

# --- CLASSES DE BOTÕES COM TOOLTIPS ---
class TooltipMDIconButton(MDIconButton, MDTooltip):
    """Botão de Ícone que herda de MDTooltip para ter a funcionalidade."""
    pass

class TooltipMDRaisedButton(MDRaisedButton, MDTooltip):
    """Botão Elevado que herda de MDTooltip para ter a funcionalidade."""
    pass

class TooltipMDFloatingActionButton(MDFloatingActionButton, MDTooltip):
    """Botão Flutuante que herda de MDTooltip para ter a funcionalidade."""
    pass

class TooltipMDFlatButton(MDFlatButton, MDTooltip):
    """Botão Plano que herda de MDTooltip para ter a funcionalidade."""
    pass


# --- JANELA DE EDIÇÃO POP-UP ---
class EditWindow(ModalView):
    """
    Define a janela pop-up (ModalView) para
    editar, adicionar ou deletar ingredientes da base de dados.
    """
    def __init__(self, logic_instance, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.9, 0.9)
        self.logic = logic_instance
        
        # Variáveis de estado
        self.current_food_name = None
        self.nutrient_fields = {} 
        self.edit_mode = 'update' 
        self.id_field = None 
        self.dialog = None 
        
        # 1. O wrapper FloatLayout (único filho do ModalView)
        root_float_layout = FloatLayout()

        # 2. Layout principal (formulário)
        main_layout = BoxLayout(
            orientation='vertical', 
            padding=dp(20), 
            spacing=dp(10),
            size_hint=(1, 1), # Garante que ele preencha o root_float_layout
            pos_hint={'x': 0, 'y': 0}
        )

        # Barra de título com botão de fechar
        top_bar = MDBoxLayout(adaptive_height=True)
        top_bar.add_widget(MDLabel(text="Editar Base de Dados", font_style="H6"))
        
        close_button = TooltipMDIconButton(
            icon="close", 
            pos_hint={'center_y': 0.5}, 
            tooltip_text="Fechar Janela"
        )
        close_button.bind(on_press=self.on_cancel)
        top_bar.add_widget(close_button)
        main_layout.add_widget(top_bar)

        self.search_input = MDTextField(hint_text='Buscar ingrediente para editar...')
        self.search_input.bind(text=self.on_search_text)
        main_layout.add_widget(self.search_input)

        self.suggestions_scroll = MDScrollView(size_hint_y=None, height=0)
        self.suggestions_grid = MDGridLayout(cols=1, adaptive_height=True, spacing=5)
        self.suggestions_scroll.add_widget(self.suggestions_grid)
        main_layout.add_widget(self.suggestions_scroll)

        # ScrollView principal para os campos de edição (nutrientes)
        fields_scroll = MDScrollView(
            scroll_type=['bars', 'content'], 
            bar_width=dp(10),
            size_hint_y=1 # Força a expansão
        )
        self.fields_grid = MDGridLayout(cols=1, spacing=dp(10), adaptive_height=True)
        self.fields_grid.bind(minimum_height=self.fields_grid.setter('height'))
        fields_scroll.add_widget(self.fields_grid)
        main_layout.add_widget(fields_scroll)
        
        # Layout para os botões de ação
        button_layout = MDBoxLayout(adaptive_height=True, spacing=dp(10), padding=(0, dp(10), 0, 0))
        
        save_button = TooltipMDRaisedButton(
            text="Salvar Alterações", 
            md_bg_color=App.get_running_app().theme_cls.primary_color, 
            tooltip_text="Salvar alterações no CSV"
        )
        save_button.bind(on_press=self.on_save)
        button_layout.add_widget(save_button)
        
        self.delete_button = TooltipMDRaisedButton(
            text="Deletar", 
            md_bg_color=App.get_running_app().theme_cls.error_color,
            disabled=True,
            tooltip_text="Deletar este ingrediente do CSV"
        )
        self.delete_button.bind(on_press=self.on_delete_press)
        button_layout.add_widget(self.delete_button)
        
        cancel_button = TooltipMDFlatButton(
            text="Cancelar", 
            tooltip_text="Fechar sem salvar"
        )
        cancel_button.bind(on_press=self.on_cancel)
        button_layout.add_widget(cancel_button)
        
        main_layout.add_widget(button_layout)
        
        # 3. Crie o botão flutuante
        new_food_button = TooltipMDFloatingActionButton(
            icon="plus",
            tooltip_text="Criar Novo Ingrediente",
            size_hint=(None, None), # Impede o botão de se expandir
            size=(dp(56), dp(56)), # Define o tamanho fixo
            pos_hint={'right': 0.98, 'y': 0.03}, # Posição no canto
            md_bg_color=App.get_running_app().theme_cls.primary_color,
        )
        new_food_button.bind(on_press=self.on_new_food)
        
        # 4. Adiciona o formulário e o botão ao wrapper FloatLayout
        root_float_layout.add_widget(main_layout)
        root_float_layout.add_widget(new_food_button)
        
        # 5. Adiciona o wrapper como o *único* filho do ModalView
        self.add_widget(root_float_layout)


    def reset_state(self):
        """Limpa todos os campos e reseta a janela para o estado inicial."""
        self.search_input.text = ""
        self.current_food_name = None
        self.nutrient_fields.clear()
        self.id_field = None
        self.suggestions_grid.clear_widgets()
        self.suggestions_scroll.height = 0
        self.fields_grid.clear_widgets()
        self.edit_mode = 'update'
        self.delete_button.disabled = True
        print("[EditWindow] Janela resetada para o estado inicial.")

    def on_search_text(self, instance, value):
        """Atualiza as sugestões de busca ao digitar."""
        self.suggestions_grid.clear_widgets()
        self.suggestions_scroll.height = 0
        suggestions = self.logic.get_suggestions(value)
        if suggestions:
            self.suggestions_scroll.height = dp(150)
            self.suggestions_grid.height = len(suggestions) * dp(45)
            for food_name in suggestions:
                btn = MDRaisedButton(text=food_name, size_hint_y=None, height=40)
                btn.bind(on_press=partial(self.select_food_to_edit, food_name))
                self.suggestions_grid.add_widget(btn)

    def select_food_to_edit(self, food_name, instance):
        """Preenche os campos de edição com os dados do ingrediente selecionado."""
        self.search_input.text = food_name
        self.current_food_name = food_name
        self.suggestions_grid.clear_widgets()
        self.suggestions_scroll.height = 0
        self.fields_grid.clear_widgets()
        self.nutrient_fields.clear()
        
        food_details = self.logic.get_food_details(food_name)
        
        if food_details:
            self.edit_mode = 'update'
            self.delete_button.disabled = False
            for key, value in food_details.items():
                row_layout = MDBoxLayout(adaptive_height=True, spacing=dp(10))
                friendly_name = FRIENDLY_NAMES.get(key, key)
                label = MDLabel(text=friendly_name, size_hint_x=0.4, adaptive_height=True)
                row_layout.add_widget(label)
                field = MDTextField(text=str(value), size_hint_x=0.6)
                if key == 'Numero_do_Alimento':
                    field.disabled = True
                    self.id_field = field
                else:
                    self.nutrient_fields[key] = field
                row_layout.add_widget(field)
                self.fields_grid.add_widget(row_layout)

    def on_new_food(self, instance):
        """Limpa todos os campos e prepara para adicionar um novo ingrediente."""
        self.reset_state()
        self.edit_mode = 'add'
        new_id = self.logic.get_next_food_id()
        all_columns = self.logic.taco_df.columns
        
        for col_name in all_columns:
            row_layout = MDBoxLayout(adaptive_height=True, spacing=dp(10))
            friendly_name = FRIENDLY_NAMES.get(col_name, col_name)
            label = MDLabel(text=friendly_name, size_hint_x=0.4, adaptive_height=True)
            row_layout.add_widget(label)
            
            if col_name == 'Numero_do_Alimento':
                field = MDTextField(text=str(new_id), disabled=True, size_hint_x=0.6)
                self.id_field = field
            else:
                field = MDTextField(text="", size_hint_x=0.6)
                self.nutrient_fields[col_name] = field
            
            row_layout.add_widget(field)
            self.fields_grid.add_widget(row_layout)
        
        toast("Campos limpos. Preencha os dados do novo ingrediente.")

    def on_save(self, instance):
        """Coleta os dados de todos os campos e salva no CSV."""
        new_data = {}
        for key, field in self.nutrient_fields.items():
            value = field.text.strip()
            new_data[key] = value if value else 'NA' 

        if self.edit_mode == 'update' and self.current_food_name:
            edited_food_name = new_data.get('Descricao_dos_alimentos', self.current_food_name)
            if not edited_food_name or edited_food_name == 'NA':
                toast("O campo 'Descrição do Alimento' é obrigatório.")
                return
            success = self.logic.update_and_save_food(self.current_food_name, new_data)
            if success:
                toast(f"'{self.current_food_name}' salvo com sucesso!")
                self.select_food_to_edit(edited_food_name, None)
            else:
                toast("Erro ao salvar. Verifique o console.")
                
        elif self.edit_mode == 'add':
            new_data['Numero_do_Alimento'] = self.id_field.text
            food_name = new_data.get('Descricao_dos_alimentos', 'Novo Alimento')
            if food_name == 'NA' or not food_name:
                toast("O campo 'Descrição do Alimento' é obrigatório.")
                return
            success = self.logic.add_and_save_new_food(new_data)
            if success:
                toast(f"Novo alimento '{food_name}' salvo com sucesso!")
                self.reset_state() 
            else:
                toast("Erro ao salvar. Verifique o console.")

    def on_cancel(self, instance):
        """Fecha a janela modal."""
        self.dismiss()

    def on_delete_press(self, instance):
        """Abre a caixa de diálogo de confirmação de exclusão."""
        if not self.current_food_name:
            return
        if not self.dialog:
            self.dialog = MDDialog(
                title="Deletar Ingrediente?",
                text=f"Tem certeza que deseja deletar permanentemente o item: [b]{self.current_food_name}[/b]? Esta ação não pode ser desfeita.",
                buttons=[
                    MDFlatButton(text="CANCELAR", on_release=lambda *args: self.dialog.dismiss()),
                    MDRaisedButton(text="DELETAR", md_bg_color=App.get_running_app().theme_cls.error_color, on_release=self.confirm_delete),
                ],
            )
        else:
             self.dialog.text = f"Tem certeza que deseja deletar permanentemente o item: [b]{self.current_food_name}[/b]? Esta ação não pode ser desfeita."
        self.dialog.open()

    def confirm_delete(self, instance):
        """Chamado se o usuário confirmar a exclusão. Deleta o item e reseta."""
        if not self.current_food_name:
            return
        success = self.logic.delete_and_save_food(self.current_food_name)
        if success:
            toast(f"'{self.current_food_name}' deletado com sucesso.")
            self.reset_state()
        else:
            toast("Erro ao deletar o item.")
        self.dialog.dismiss()

    def dismiss(self, *args, **kwargs):
        """Define a flag de controle da janela antes de fechar."""
        App.get_running_app().edit_window_open = False
        return super().dismiss(*args, **kwargs)


# --- JANELA DE VISUALIZAÇÃO COMPLETA ---
class ViewFullTableWindow(ModalView):
    """
    Define a janela pop-up (ModalView) para MOSTRAR
    TODOS os nutrientes da receita calculada.
    """
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.9, 0.9)

        # *** INÍCIO DA CORREÇÃO ***
        
        # 1. Usa BoxLayout padrão (NÃO MDBoxLayout) como layout principal.
        main_layout = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(10))

        # 2. Define uma ALTURA FIXA para a barra de título.
        top_bar = MDBoxLayout(size_hint_y=None, height=dp(56)) 
        self.title_label = MDLabel(text="Tabela Nutricional Completa", font_style="H6")
        top_bar.add_widget(self.title_label)
        
        close_button = TooltipMDIconButton(
            icon="close", 
            pos_hint={'center_y': 0.5}, 
            tooltip_text="Fechar Janela"
        )
        close_button.bind(on_press=self.on_cancel)
        top_bar.add_widget(close_button)
        main_layout.add_widget(top_bar)

        # 3. Define o ScrollView para EXPANDIR e preencher o resto.
        fields_scroll = MDScrollView(
            scroll_type=['bars', 'content'], 
            bar_width=dp(10),
            size_hint_y=1 # Força a expansão
        )
        self.fields_grid = MDGridLayout(cols=3, spacing=dp(10), adaptive_height=True)
        self.fields_grid.bind(minimum_height=self.fields_grid.setter('height'))
        fields_scroll.add_widget(self.fields_grid)
        main_layout.add_widget(fields_scroll)
        
        # 4. Adiciona o main_layout diretamente ao ModalView
        self.add_widget(main_layout)
        
        # *** FIM DA CORREÇÃO ***

    def format_value(self, value, unit):
        """Função de arredondamento (copiada da classe principal)."""
        val_decimal = Decimal(str(value))
        is_micro = unit in ["mg", "mcg"]
        if val_decimal >= 100:
            return str(val_decimal.quantize(Decimal('1'), rounding=ROUND_HALF_UP))
        elif 10 <= val_decimal < 100:
            return str(val_decimal.quantize(Decimal('1'), rounding=ROUND_HALF_UP))
        elif 1 <= val_decimal < 10:
            return str(val_decimal.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))
        elif 0 < val_decimal < 1:
            return str(val_decimal.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)) if is_micro else str(val_decimal.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))
        return "0,00" if is_micro else "0,0"

    def populate_data(self, all_nutrients_list, portion_size):
        """Preenche a tabela com todos os nutrientes."""
        self.fields_grid.clear_widgets()
        self.title_label.text = f"Tabela Completa (Porção de {portion_size:.0f}g)"

        self.fields_grid.add_widget(MDLabel(text="Nutriente", font_style="Overline"))
        self.fields_grid.add_widget(MDLabel(text=f"Qtd/Porção ({portion_size:.0f}g)", font_style="Overline"))
        self.fields_grid.add_widget(MDLabel(text="Qtd/100g", font_style="Overline"))

        if not all_nutrients_list:
            return

        # Itera sobre a LISTA (que já está na ordem do CSV)
        for nutrient in all_nutrients_list:
            val_100g = nutrient['value_100g']
            val_porc = (val_100g / 100.0) * portion_size
            unit = nutrient['unit']

            formatted_val_porc = self.format_value(val_porc, unit).replace('.', ',')
            formatted_val_100g = self.format_value(val_100g, unit).replace('.', ',')

            self.fields_grid.add_widget(MDLabel(text=nutrient['name'], adaptive_height=True))
            self.fields_grid.add_widget(MDTextField(text=f"{formatted_val_porc} {unit}", disabled=True))
            self.fields_grid.add_widget(MDTextField(text=f"{formatted_val_100g} {unit}", disabled=True))

    def on_cancel(self, instance):
        self.dismiss()

    def dismiss(self, *args, **kwargs):
        App.get_running_app().view_window_open = False
        return super().dismiss(*args, **kwargs)


# --- UI PRINCIPAL ---
class TacoCalculator(MDBoxLayout):
    """Classe principal do layout da calculadora."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        self.logic = App.get_running_app().logic
        
        if self.logic.taco_df is None:
            self.add_widget(MDLabel(text="ERRO CRÍTICO: 'taco_data.csv' não foi encontrado!", halign='center', theme_text_color="Error"))
            return

        self.orientation = 'vertical'
        self.padding = 20
        self.spacing = 10
        self.ingredients_list = []
        self.full_nutrition_data = None
        
        top_bar = MDBoxLayout(adaptive_height=True, padding=(dp(10), 0, dp(10), 0), spacing=dp(10))
        logo = Image(source=LOGO_FILE_PATH, size_hint=(None, None), size=(dp(170), dp(170)))
        title_label = MDLabel(text='NutriGuide', font_style='H3', halign='center', size_hint_x=1)
        
        edit_button = TooltipMDIconButton(
            icon="database-edit", 
            pos_hint={'center_y': 0.5}, 
            tooltip_text="Editar base de dados"
        ) 
        edit_button.bind(on_press=App.get_running_app().open_edit_window) 
        top_bar.add_widget(logo)
        top_bar.add_widget(title_label)
        top_bar.add_widget(edit_button)
        self.add_widget(top_bar)
        
        self.ingredient_input = MDTextField(hint_text='Digite o nome do ingrediente (mín. 2 letras)')
        self.ingredient_input.bind(text=self.on_text_change)
        self.add_widget(self.ingredient_input)

        self.suggestions_scroll = MDScrollView(size_hint_y=None, height=0)
        self.suggestions_grid = MDGridLayout(cols=1, adaptive_height=True, spacing=5)
        self.suggestions_scroll.add_widget(self.suggestions_grid)
        self.add_widget(self.suggestions_scroll)

        input_layout = MDGridLayout(cols=3, adaptive_height=True, spacing=10, padding=(0, 10))
        self.quantity_input = MDTextField(hint_text='Qtd (g)', input_filter='float')
        input_layout.add_widget(self.quantity_input)
        
        add_button = TooltipMDRaisedButton(
            text='Adicionar', 
            tooltip_text="Adicionar ingrediente à receita"
        )
        add_button.bind(on_press=self.add_ingredient)
        input_layout.add_widget(add_button)
        self.add_widget(input_layout)

        self.add_widget(MDLabel(text='Sua Receita:', font_style='H6', size_hint_y=None, height=40))
        recipe_scroll = MDScrollView(size_hint_y=1) 
        self.recipe_grid = MDGridLayout(cols=1, adaptive_height=True, spacing=5)
        recipe_scroll.add_widget(self.recipe_grid)
        self.add_widget(recipe_scroll)
        
        self.portion_input = MDTextField(hint_text='Tamanho da Porção (g)', input_filter='float', size_hint_y=None, height=dp(50), pos_hint={'center_x': 0.5})
        self.portion_input.bind(text=self.check_button_states) 
        self.add_widget(self.portion_input)
        
        action_buttons_layout = MDBoxLayout(adaptive_height=True, spacing=10, padding=10)
        
        self.calculate_button = TooltipMDRaisedButton(
            text='Calcular Tabela Obrigatória', 
            pos_hint={'center_x': 0.5},
            disabled=True,
            tooltip_text="Calcular a tabela com nutrientes obrigatórios"
        )
        self.calculate_button.bind(on_press=self.calculate_nutrition)
        action_buttons_layout.add_widget(self.calculate_button)

        self.view_full_button = TooltipMDRaisedButton(
            text='Ver Tabela Completa', 
            md_bg_color=App.get_running_app().theme_cls.accent_color,
            pos_hint={'center_x': 0.5},
            disabled=True,
            tooltip_text="Ver todos os nutrientes da receita"
        )
        self.view_full_button.bind(on_press=App.get_running_app().open_view_window)
        action_buttons_layout.add_widget(self.view_full_button)
        
        clear_button = TooltipMDRaisedButton(
            text='Limpar', 
            md_bg_color=App.get_running_app().theme_cls.error_color,
            pos_hint={'center_x': 0.5},
            tooltip_text="Limpar a receita e os resultados"
        )
        clear_button.bind(on_press=self.clear_recipe)
        action_buttons_layout.add_widget(clear_button)
        self.add_widget(action_buttons_layout)

        self.result_scroll_view = MDScrollView(size_hint_y=1.5)
        self.table_container = MDBoxLayout(orientation='vertical', adaptive_height=True)
        self.table_container.bind(minimum_height=self.table_container.setter('height'))
        self.result_scroll_view.add_widget(self.table_container)
        self.add_widget(self.result_scroll_view)
        
        self.update_recipe_display()

    def format_value(self, value, unit):
        """Aplica as regras de arredondamento da ANVISA."""
        val_decimal = Decimal(str(value))
        is_micro = unit in ["mg", "mcg"]
        if val_decimal >= 100:
            return str(val_decimal.quantize(Decimal('1'), rounding=ROUND_HALF_UP))
        elif 10 <= val_decimal < 100:
            return str(val_decimal.quantize(Decimal('1'), rounding=ROUND_HALF_UP))
        elif 1 <= val_decimal < 10:
            return str(val_decimal.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))
        elif 0 < val_decimal < 1:
            return str(val_decimal.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)) if is_micro else str(val_decimal.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))
        return "0,00" if is_micro else "0,0"

    def check_button_states(self, *args):
        """Habilita/Desabilita os botões de cálculo baseado nas entradas."""
        portion_ok = False
        try:
            portion_ok = float(self.portion_input.text.strip()) > 0
        except ValueError:
            pass 
            
        recipe_ok = bool(self.ingredients_list)
        can_calculate = portion_ok and recipe_ok
        
        self.calculate_button.disabled = not can_calculate
        
        # O botão 'Ver Completa' só é habilitado se um cálculo foi feito
        data_is_calculated = self.full_nutrition_data is not None
        self.view_full_button.disabled = not (can_calculate and data_is_calculated)

    def on_text_change(self, instance, value):
        """Mostra sugestões de autocompletar na tela principal."""
        self.suggestions_grid.clear_widgets()
        self.suggestions_scroll.height = 0
        suggestions = self.logic.get_suggestions(value)
        if suggestions:
            self.suggestions_scroll.height = dp(150)
            self.suggestions_grid.height = len(suggestions) * dp(45)
            for food_name in suggestions:
                btn = MDRaisedButton(text=food_name, size_hint_y=None, height=40)
                btn.bind(on_press=partial(self.select_suggestion, food_name))
                self.suggestions_grid.add_widget(btn)

    def select_suggestion(self, suggestion_text, instance):
        """Preenche o campo de ingrediente ao clicar na sugestão."""
        self.ingredient_input.text = suggestion_text
        self.suggestions_grid.clear_widgets()
        self.suggestions_scroll.height = 0

    def update_recipe_display(self):
        """Atualiza a lista visual de ingredientes da receita."""
        self.recipe_grid.clear_widgets()
        if not self.ingredients_list:
            self.recipe_grid.add_widget(MDLabel(text="Nenhum ingrediente adicionado.", adaptive_height=True))
        else:
            self.recipe_grid.height = len(self.ingredients_list) * dp(45)
            for ingredient in self.ingredients_list:
                item_layout = MDBoxLayout(adaptive_height=True)
                item_layout.add_widget(MDLabel(text=f"- {ingredient['name']} ({ingredient['quantity']}g)", adaptive_height=True))
                remove_button = TooltipMDIconButton(
                    icon='delete-outline', 
                    theme_text_color="Error", 
                    tooltip_text="Remover este item"
                )
                remove_button.bind(on_press=partial(self.remove_ingredient, ingredient))
                item_layout.add_widget(remove_button)
                self.recipe_grid.add_widget(item_layout)
        self.check_button_states() # Atualiza o estado dos botões

    def add_ingredient(self, instance):
        """Adiciona um ingrediente à lista 'self.ingredients_list'."""
        name = self.ingredient_input.text.strip()
        quantity_text = self.quantity_input.text.strip()
        if not self.logic.is_valid_food(name): return
        try:
            quantity = float(quantity_text)
            if quantity <= 0: raise ValueError
            self.ingredients_list.append({'name': name, 'quantity': quantity})
            self.update_recipe_display()
            self.ingredient_input.text = ""
            self.quantity_input.text = ""
        except ValueError:
            pass

    def remove_ingredient(self, ingredient_to_remove, instance):
        """Remove um ingrediente da lista 'self.ingredients_list'."""
        self.ingredients_list.remove(ingredient_to_remove)
        self.update_recipe_display()
        self.check_button_states() # Atualiza o estado dos botões

    def clear_recipe(self, instance):
        """Limpa a lista de ingredientes e a tabela de resultados."""
        self.ingredients_list.clear()
        self.update_recipe_display()
        self.table_container.clear_widgets()
        self.full_nutrition_data = None
        self.portion_input.text = ""
        self.check_button_states()

    def calculate_nutrition(self, instance):
        """Função principal de cálculo e exibição da tabela."""
        self.table_container.clear_widgets()
        self.view_full_button.disabled = True
        self.full_nutrition_data = None

        try:
            portion_size = float(self.portion_input.text)
            if portion_size <= 0: raise ValueError
        except ValueError:
            portion_size = 100.0
            self.portion_input.text = "100"

        recipe_data = self.logic.calculate_totals(self.ingredients_list)
        
        total_recipe_weight = recipe_data.get('total_weight', 1)
        nutrient_totals_list = recipe_data.get('mandatory_nutrients', [])
        self.full_nutrition_data = recipe_data.get('all_nutrients', [])
        
        if not self.ingredients_list:
            total_recipe_weight = 1
        
        if portion_size > total_recipe_weight and total_recipe_weight > 1:
            error_label = MDLabel(text=f"[color=ff3333]ERRO: A porção ({portion_size}g) não pode ser maior que o peso total ({total_recipe_weight}g).[/color]", halign="center", markup=True, adaptive_height=True)
            self.table_container.add_widget(error_label)
            return

        if not nutrient_totals_list: return

        row_data = []
        for nutrient in nutrient_totals_list:
            value_per_100g = nutrient['value_100g']
            value_per_porcao = (value_per_100g / 100.0) * portion_size
            vd_per_100g = nutrient['vd_100g']
            percent_vd_for_portion = (vd_per_100g / 100.0) * portion_size
            formatted_value_porcao = self.format_value(value_per_porcao, nutrient['unit'])
            formatted_value_100g = self.format_value(value_per_100g, nutrient['unit'])
            
            row_data.append((
                nutrient['name'],
                f"{formatted_value_porcao.replace('.', ',')} {nutrient['unit']}",
                f"{formatted_value_100g.replace('.', ',')} {nutrient['unit']}",
                f"{percent_vd_for_portion:.0f}%" if nutrient['has_vdr'] else "**"
            ))

        title_label = MDLabel(text=f"INFORMAÇÃO NUTRICIONAL\nPorção de {portion_size:.0f}g", halign="center", font_style="H6", adaptive_height=True, padding_y=15)
        self.table_container.add_widget(title_label)
        
        rows_num = max(1, len(row_data))
        table_height = dp(48 * rows_num + 40)
        
        table = MDDataTable(
            size_hint=(1, None), height=table_height, use_pagination=False, rows_num=rows_num,
            column_data=[("Nutriente", dp(40)), (f"Qtd/Porção", dp(20)), ("Qtd/100g", dp(20)), ("%VD(*)", dp(15))],
            row_data=row_data
        )
        self.table_container.add_widget(table)
        
        footer_label = MDLabel(
            text=("(*)% Valores Diários de referência com base em uma dieta de 2.000 kcal.\n(**) Valor Diário não estabelecido."),
            font_style="Caption", adaptive_height=True, height=dp(60)
        )
        self.table_container.add_widget(footer_label)
        
        self.view_full_button.disabled = False # Habilita o botão


# --- CLASSE PRINCIPAL DO APP ---
class TacoApp(MDApp):
    """Classe principal da aplicação (herda de MDApp)."""
    def build(self):
        """Inicializa a aplicação."""
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Green"
        self.title = "Calculadora Nutricional"
        
        self.logic = TacoLogic(csv_path=CSV_FILE_PATH)
        self.edit_window = EditWindow(logic_instance=self.logic)
        self.edit_window_open = False
        
        self.view_window = ViewFullTableWindow()
        self.view_window_open = False
        
        if self.logic.taco_df is not None:
            return TacoCalculator() 
        else:
            return MDBoxLayout(MDLabel(text="ERRO CRÍTICO: 'taco_data.csv' não foi encontrado!", halign='center', theme_text_color="Error"))

    def open_edit_window(self, instance):
        """Abre a janela modal de edição."""
        if not self.edit_window_open:
            self.edit_window.reset_state() 
            self.edit_window.open()
            self.edit_window_open = True
            
    def open_view_window(self, instance):
        """Abre a janela modal de visualização completa."""
        if not self.view_window_open:
            try:
                portion_size = float(self.root.portion_input.text)
                if portion_size <= 0: portion_size = 100.0
            except ValueError:
                portion_size = 100.0
            
            all_data = self.root.full_nutrition_data
            
            self.view_window.populate_data(all_data, portion_size)
            self.view_window.open()
            self.view_window_open = True


if __name__ == '__main__':
    TacoApp().run() # Ponto de entrada do programa.