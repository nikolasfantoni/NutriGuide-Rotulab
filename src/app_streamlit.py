"""
app_streamlit.py

Streamlit web application for NutriGuide - Calculadora Nutricional
With Authentication and Role-Based Access Control
"""

import streamlit as st
import pandas as pd
from decimal import Decimal, ROUND_HALF_UP
import unicodedata
import os
from pathlib import Path
from datetime import datetime
from streamlit_searchbox import st_searchbox
from taco_logic_db import TacoLogicDB, VDR_VALUES, FRIENDLY_NAMES, DISPLAY_MAP
from auth_system import AuthSystem

# Get the directory where this script is located
SCRIPT_DIR = Path(__file__).parent
LOGO_PATH = SCRIPT_DIR / 'logo_rotulab.png'

# Page configuration
st.set_page_config(
    page_title="NutriGuide - Calculadora Nutricional",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling (Light theme only)
def load_custom_css():
    # Fixed light theme colors
    bg_color = "#ffffff"
    secondary_bg = "#f0f2f6"
    text_color = "#262730"
    border_color = "#e6e6e6"
    sidebar_bg = "#f0f2f6"
    
    # Use a unique key
    css_key = "custom_css_light"
    
    st.markdown(f"""
        <style id="{css_key}">
        /* Force theme colors - PRIORITY MAXIMUM */
        :root {{
            --bg-color: {bg_color};
            --secondary-bg: {secondary_bg};
            --text-color: {text_color};
            --border-color: {border_color};
        }}
        /* Hide Streamlit header and menu */
        #MainMenu {{visibility: hidden;}}
        header {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        
        /* Hide deploy button */
        .stDeployButton {{display: none;}}
        
        /* Main app background */
        .stApp {{
            background-color: {bg_color};
            color: {text_color};
        }}
        
        /* Sidebar */
        [data-testid="stSidebar"] {{
            background-color: {sidebar_bg};
        }}
        
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
            color: {text_color};
        }}
        
        /* Sidebar font sizes */
        [data-testid="stSidebar"] {{
            font-size: 0.85rem;
        }}
        
        [data-testid="stSidebar"] h1 {{
            font-size: 1.5rem;
        }}
        
        [data-testid="stSidebar"] h2 {{
            font-size: 1.2rem;
        }}
        
        [data-testid="stSidebar"] h3 {{
            font-size: 1rem;
        }}
        
        [data-testid="stSidebar"] button {{
            font-size: 0.85rem;
        }}
        
        [data-testid="stSidebar"] .stMetric {{
            font-size: 0.85rem;
        }}
        
        [data-testid="stSidebar"] .stMetric label {{
            font-size: 0.8rem;
        }}
        
        [data-testid="stSidebar"] .stMetric [data-testid="stMetricValue"] {{
            font-size: 1.1rem;
        }}
        
        /* Sidebar collapse/expand button - SEMPRE VISÍVEL */
        [data-testid="collapsedControl"],
        .css-1544g2n,
        button[kind="headerNoPadding"] {{
            display: block !important;
            visibility: visible !important;
            opacity: 1 !important;
            background-color: {secondary_bg} !important;
            color: {text_color} !important;
            border: 1px solid {border_color} !important;
            padding: 8px !important;
            cursor: pointer !important;
        }}
        
        /* Hover no botão de collapse */
        [data-testid="collapsedControl"]:hover,
        button[kind="headerNoPadding"]:hover {{
            background-color: #e0e0e0 !important;
            border-color: #4CAF50 !important;
        }}
        
        /* Ícone dentro do botão */
        [data-testid="collapsedControl"] svg,
        button[kind="headerNoPadding"] svg {{
            color: {text_color} !important;
            fill: {text_color} !important;
        }}
        
        /* Text elements */
        .stMarkdown, p, span, label {{
            color: {text_color} !important;
        }}
        
        /* Headers */
        h1, h2, h3, h4, h5, h6 {{
            color: {text_color} !important;
        }}
        
        /* Input fields - FORÇA estilos */
        .stTextInput input, 
        .stNumberInput input, 
        .stSelectbox select,
        input[type="text"],
        input[type="number"] {{
            background-color: {secondary_bg} !important;
            color: {text_color} !important;
            border: 2px solid {border_color} !important;
            font-weight: 500 !important;
        }}
        
        /* Input placeholder - MAIS VISÍVEL */
        .stTextInput input::placeholder,
        .stNumberInput input::placeholder,
        input::placeholder {{
            color: #666666 !important;
            opacity: 1 !important;
            font-weight: 400 !important;
        }}
        
        /* Input focus */
        .stTextInput input:focus, 
        .stNumberInput input:focus,
        input:focus {{
            border-color: #4CAF50 !important;
            box-shadow: 0 0 0 0.2rem rgba(76, 175, 80, 0.25) !important;
            outline: none !important;
        }}
        
        /* Selectbox/Dropdown - FORÇA COMPLETA */
        .stSelectbox,
        .stSelectbox > div,
        [data-baseweb="select"] {{
            background-color: {secondary_bg} !important;
        }}
        
        .stSelectbox > div > div,
        [data-baseweb="select"] > div {{
            background-color: {secondary_bg} !important;
            color: {text_color} !important;
            border: 2px solid {border_color} !important;
        }}
        
        /* Selectbox - Input interno */
        .stSelectbox input,
        [data-baseweb="select"] input {{
            background-color: {secondary_bg} !important;
            color: {text_color} !important;
        }}
        
        /* Selectbox - Texto selecionado */
        .stSelectbox [data-baseweb="select"] span,
        [data-baseweb="select"] span {{
            color: {text_color} !important;
        }}
        
        /* Selectbox - Dropdown menu (lista de opções) */
        [role="listbox"],
        [data-baseweb="popover"],
        .stSelectbox ul,
        [data-baseweb="menu"] {{
            background-color: {secondary_bg} !important;
            border: 1px solid {border_color} !important;
        }}
        
        /* Selectbox - Opções individuais */
        [role="option"],
        .stSelectbox li,
        [data-baseweb="menu"] li {{
            background-color: {secondary_bg} !important;
            color: {text_color} !important;
        }}
        
        /* Selectbox - Hover nas opções */
        [role="option"]:hover,
        .stSelectbox li:hover,
        [data-baseweb="menu"] li:hover {{
            background-color: #e0e0e0 !important;
            color: {text_color} !important;
        }}
        
        /* Selectbox - Opção selecionada */
        [aria-selected="true"] {{
            background-color: #d0d0d0 !important;
        }}
        
        /* File Uploader - FORÇA estilos */
        .stFileUploader {{
            background-color: {secondary_bg} !important;
        }}
        
        .stFileUploader > div {{
            background-color: {secondary_bg} !important;
            border: 2px solid {border_color} !important;
        }}
        
        .stFileUploader label,
        .stFileUploader [data-testid="stFileUploaderDropzone"] {{
            color: {text_color} !important;
            background-color: {secondary_bg} !important;
        }}
        
        .stFileUploader [data-testid="stFileUploaderDropzoneInstructions"] {{
            color: {text_color} !important;
        }}
        
        .stFileUploader section {{
            background-color: {secondary_bg} !important;
            border: 2px dashed {border_color} !important;
        }}
        
        .stFileUploader section:hover {{
            border-color: #4CAF50 !important;
        }}
        
        .stFileUploader button {{
            color: {text_color} !important;
            background-color: {secondary_bg} !important;
            border: 1px solid {border_color} !important;
        }}
        
        /* Dataframes - FORÇA EXTREMA COM TODOS OS SELETORES */
        .stDataFrame,
        .stDataFrame > div,
        .stDataFrame [data-testid="stDataFrame"],
        .stDataFrame div[data-testid="stDataFrameResizable"],
        div[data-testid="stDataFrame"],
        [data-testid="stDataFrame"] {{
            background-color: {bg_color} !important;
            color: {text_color} !important;
        }}
        
        /* DataFrame - Container e wrappers */
        .stDataFrame iframe,
        .stDataFrame > div > div,
        .dataframe-container {{
            background-color: {bg_color} !important;
        }}
        
        /* DataFrame - Estrutura interna */
        .stDataFrame table,
        [data-testid="stDataFrame"] table,
        table.dataframe {{
            background-color: {bg_color} !important;
            color: {text_color} !important;
        }}
        
        /* DataFrame - Headers (cabeçalho) - MÁXIMA ESPECIFICIDADE */
        .stDataFrame thead,
        .stDataFrame thead tr,
        .stDataFrame thead tr th,
        .stDataFrame th,
        [data-testid="stDataFrame"] thead th,
        table.dataframe thead th,
        .dataframe thead th {{
            background-color: {secondary_bg} !important;
            color: {text_color} !important;
            border-bottom: 2px solid {border_color} !important;
            font-weight: 600 !important;
        }}
        
        /* DataFrame - Body (células) - MÁXIMA ESPECIFICIDADE */
        .stDataFrame tbody,
        .stDataFrame tbody tr,
        .stDataFrame tbody tr td,
        .stDataFrame td,
        [data-testid="stDataFrame"] tbody td,
        table.dataframe tbody td,
        .dataframe tbody td {{
            background-color: {bg_color} !important;
            color: {text_color} !important;
            border: 1px solid {border_color} !important;
        }}
        
        /* DataFrame - Hover nas linhas */
        .stDataFrame tbody tr:hover,
        .stDataFrame tbody tr:hover td,
        [data-testid="stDataFrame"] tbody tr:hover td {{
            background-color: #d0d0d0 !important;
        }}
        
        /* DataFrame - Células específicas e texto interno */
        .stDataFrame td > div,
        .stDataFrame th > div,
        .stDataFrame td span,
        .stDataFrame th span,
        [data-testid="stDataFrame"] td > div,
        [data-testid="stDataFrame"] th > div {{
            color: {text_color} !important;
            background-color: transparent !important;
        }}
        
        /* Buttons - FORÇA COMPLETA */
        .stButton button,
        .stButton > button,
        button[kind="primary"],
        button[kind="secondary"],
        button[type="submit"],
        .stFormSubmitButton button,
        [data-testid="stFormSubmitButton"] button,
        form button {{
            width: 100%;
            background-color: {secondary_bg} !important;
            color: {text_color} !important;
            border: 1px solid {border_color} !important;
        }}
        
        .stButton button:hover,
        .stFormSubmitButton button:hover,
        button[type="submit"]:hover,
        form button:hover {{
            background-color: #e0e0e0 !important;
            border-color: #4CAF50 !important;
        }}
        
        /* Download Button */
        .stDownloadButton button {{
            background-color: {secondary_bg} !important;
            color: {text_color} !important;
            border: 1px solid {border_color} !important;
        }}
        
        .stDownloadButton button:hover {{
            background-color: #e0e0e0 !important;
            border-color: #4CAF50 !important;
            color: {text_color} !important;
        }}
        
        /* Divider */
        hr {{
            border-color: {border_color};
        }}
        
        /* Main header */
        .main-header {{
            text-align: center;
            padding: 1rem 0;
            background: linear-gradient(90deg, #4CAF50 0%, #45a049 100%);
            border-radius: 10px;
            margin-bottom: 2rem;
            color: white;
        }}
        
        /* Ingredient items */
        .ingredient-item {{
            background-color: rgba(76, 175, 80, 0.1);
            padding: 0.5rem;
            border-radius: 5px;
            margin: 0.3rem 0;
            color: {text_color};
        }}
        
        /* Metric containers */
        [data-testid="stMetricValue"] {{
            color: {text_color} !important;
        }}
        
        /* Info/Warning/Error boxes */
        .stAlert {{
            background-color: {secondary_bg};
            color: {text_color};
        }}
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {{
            background-color: {secondary_bg};
        }}
        
        .stTabs [data-baseweb="tab"] {{
            color: {text_color};
        }}
        
        /* Forms */
        [data-testid="stForm"] {{
            background-color: {secondary_bg};
            border-color: {border_color};
        }}
        
        /* Expander */
        .streamlit-expanderHeader {{
            background-color: {secondary_bg};
            color: {text_color};
        }}
        </style>
    """, unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    if 'ingredients' not in st.session_state:
        st.session_state.ingredients = []
    if 'nutrition_data' not in st.session_state:
        st.session_state.nutrition_data = None
    if 'show_edit_mode' not in st.session_state:
        st.session_state.show_edit_mode = False
    if 'edit_food_name' not in st.session_state:
        st.session_state.edit_food_name = None
    if 'logic' not in st.session_state:
        db_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'taco_database.db')
        st.session_state.logic = TacoLogicDB(db_path=db_path)
    if 'auth' not in st.session_state:
        db_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'taco_database.db')
        st.session_state.auth = AuthSystem(db_path=db_path)
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'show_history' not in st.session_state:
        st.session_state.show_history = False
    if 'show_admin_recipes' not in st.session_state:
        st.session_state.show_admin_recipes = False
    if 'show_user_management' not in st.session_state:
        st.session_state.show_user_management = False
    if 'food_search_version' not in st.session_state:
        st.session_state.food_search_version = 0


def refresh_food_search_widgets():
    """Força recriação dos widgets de busca de alimentos."""
    st.session_state.food_search_version += 1

# Format value according to ANVISA rules
def format_value(value, unit):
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

# Apply theme-aware styles to dataframe
def style_dataframe(df):
    """Apply inline styles to dataframe (light theme)"""
    # Fixed light theme colors
    bg_color = '#ffffff'
    header_bg = '#f0f2f6'
    text_color = '#262730'
    border_color = '#e6e6e6'
    hover_color = '#d0d0d0'
    
    # Apply styles cell by cell for maximum override
    def apply_cell_style(val):
        return f'background-color: {bg_color}; color: {text_color}; border: 1px solid {border_color}; padding: 6px;'
    
    # Apply styles using pandas Styler with cell-level styling
    styled_df = df.style\
        .set_properties(**{
            'background-color': bg_color,
            'color': text_color,
            'border': f'1px solid {border_color}',
            'text-align': 'left',
            'padding': '6px'
        })\
        .map(lambda x: f'background-color: {bg_color}; color: {text_color};')\
        .set_table_styles([
            # Header styles with MAXIMUM specificity and inline
            {'selector': 'thead th', 'props': [
                ('background-color', f'{header_bg} !important'),
                ('color', f'{text_color} !important'),
                ('font-weight', 'bold !important'),
                ('border', f'2px solid {border_color} !important'),
                ('text-align', 'left !important'),
                ('padding', '8px !important')
            ]},
            {'selector': 'th', 'props': [
                ('background-color', f'{header_bg} !important'),
                ('color', f'{text_color} !important'),
                ('font-weight', 'bold !important'),
                ('padding', '8px !important')
            ]},
            # All possible th selectors
            {'selector': 'table thead tr th', 'props': [
                ('background-color', f'{header_bg} !important'),
                ('color', f'{text_color} !important')
            ]},
            {'selector': 'thead tr:first-child th', 'props': [
                ('background-color', f'{header_bg} !important'),
                ('color', f'{text_color} !important')
            ]},
            # Body cells with maximum specificity
            {'selector': 'tbody td', 'props': [
                ('background-color', f'{bg_color} !important'),
                ('color', f'{text_color} !important'),
                ('border', f'1px solid {border_color} !important'),
                ('padding', '6px !important')
            ]},
            {'selector': 'td', 'props': [
                ('background-color', f'{bg_color} !important'),
                ('color', f'{text_color} !important')
            ]},
            {'selector': 'table tbody tr td', 'props': [
                ('background-color', f'{bg_color} !important'),
                ('color', f'{text_color} !important')
            ]},
            # Hover effect
            {'selector': 'tbody tr:hover', 'props': [
                ('background-color', f'{hover_color} !important')
            ]},
            {'selector': 'tbody tr:hover td', 'props': [
                ('background-color', f'{hover_color} !important')
            ]},
            # Table general
            {'selector': '', 'props': [
                ('border-collapse', 'collapse'),
                ('width', '100%')
            ]},
            {'selector': 'table', 'props': [
                ('background-color', f'{bg_color} !important'),
                ('color', f'{text_color} !important')
            ]}
        ])
    
    return styled_df

# Main application
def main():
    init_session_state()
    
    # Force no-cache headers
    st.markdown("""
        <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
        <meta http-equiv="Pragma" content="no-cache">
        <meta http-equiv="Expires" content="0">
    """, unsafe_allow_html=True)
    
    # Load CSS (light theme only)
    load_custom_css()
    
    # Check if user is logged in
    if st.session_state.user is None:
        show_login_page()
    else:
        show_main_app()

def show_login_page():
    """Display login page"""
    st.markdown("""
        <div style="text-align: center; padding: 2rem 0;">
            <h1>🥗 NutriGuide</h1>
            <h3>Calculadora Nutricional Profissional</h3>
            <p>Por favor, faça login para continuar</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.subheader("🔐 Login")
        
        with st.form("login_form"):
            username = st.text_input("Usuário", placeholder="Digite seu usuário")
            password = st.text_input("Senha", type="password", placeholder="Digite sua senha")
            submit = st.form_submit_button("🔑 Entrar", width='stretch')
            
            if submit:
                if username and password:
                    auth = st.session_state.auth
                    user = auth.authenticate(username, password)
                    
                    if user:
                        st.session_state.user = user
                        st.success(f"✅ Bem-vindo(a), {user['username']}!")
                        st.rerun()
                    else:
                        st.error("❌ Usuário ou senha incorretos")
                else:
                    st.warning("⚠️ Preencha todos os campos")

def show_main_app():
    """Main application after login"""
    logic = st.session_state.logic
    auth = st.session_state.auth
    user = st.session_state.user
    
    # Sidebar
    with st.sidebar:
        # Display logo if it exists
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), width='stretch')
        else:
            st.title("🥗 NutriGuide")
        
        # User info
        st.markdown(f"""
            **👤 Usuário:** {user['username']}  
            **🔑 Perfil:** {'🔧 Administrador' if user['role'] == 'admin' else '👤 Usuário'}
        """)
        
        # Back to calculator button
        if st.button("🏠 Ir para Calculadora", width='stretch', type="primary"):
            st.session_state.show_edit_mode = False
            st.session_state.show_history = False
            st.session_state.show_admin_recipes = False
            st.session_state.show_user_management = False
            st.rerun()
        
        # Logout button
        if st.button("🚪 Sair", width='stretch'):
            st.session_state.user = None
            st.session_state.ingredients = []
            st.session_state.nutrition_data = None
            st.rerun()
        
        st.divider()
        
        # Recipe info
        st.subheader("📋 Sua Receita")
        if st.session_state.ingredients:
            total_weight = sum(item['quantity'] for item in st.session_state.ingredients)
            st.metric("Total de ingredientes", len(st.session_state.ingredients))
            st.metric("Peso total", f"{total_weight:.0f}g")
        else:
            st.info("Nenhum ingrediente adicionado")
        
        st.divider()
        
        # Recipe history
        st.subheader("📚 Histórico")
        if st.button("Ver Receitas Salvas", width='stretch'):
            st.session_state.show_history = not st.session_state.show_history
            st.session_state.show_edit_mode = False
            st.session_state.show_admin_recipes = False
            st.session_state.show_user_management = False
        
        st.divider()
        
        # Database editor (Admin only)
        if user['role'] == 'admin':
            st.subheader("🗄️ Admin")
            if st.button("Editar Base de Dados", width='stretch'):
                st.session_state.show_edit_mode = not st.session_state.show_edit_mode
                st.session_state.show_history = False
                st.session_state.show_admin_recipes = False
                st.session_state.show_user_management = False
            
            if st.button("📚 Ver Todas as Receitas", width='stretch'):
                st.session_state.show_admin_recipes = not st.session_state.show_admin_recipes
                st.session_state.show_edit_mode = False
                st.session_state.show_history = False
                st.session_state.show_user_management = False
            
            if st.button("👥 Gerenciar Usuários", width='stretch'):
                st.session_state.show_user_management = not st.session_state.show_user_management
                st.session_state.show_edit_mode = False
                st.session_state.show_history = False
                st.session_state.show_admin_recipes = False
    
    # Main header
    st.markdown("""
        <div class="main-header">
            <h1>🥗 NutriGuide</h1>
            <p>Calculadora Nutricional Profissional</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Show appropriate view
    if st.session_state.show_edit_mode and user['role'] == 'admin':
        show_database_editor(logic)
    elif st.session_state.show_admin_recipes and user['role'] == 'admin':
        show_admin_recipes_view(auth, logic)
    elif st.session_state.show_user_management and user['role'] == 'admin':
        show_user_management(auth, logic)
    elif st.session_state.show_history:
        show_recipe_history(auth, logic, user)
    else:
        show_calculator(logic, auth, user)

# Calculator view
def show_calculator(logic, auth, user):
    # Ingredient input section
    st.header("➕ Adicionar Ingredientes")
    
    # Buscar todos os alimentos
    all_foods_data = logic.get_all_foods()
    all_foods_names = [food['Descricao_dos_alimentos'] for food in all_foods_data]
    
    # Função de busca que ignora acentos
    def search_foods(searchterm: str):
        if not searchterm or len(searchterm) < 2:
            return []
        
        normalized_search = logic.normalize_text(searchterm)
        results = [
            food for food in all_foods_names
            if normalized_search in logic.normalize_text(food)
        ]
        return results[:15]  # Limitar a 15 resultados
    
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        # Searchbox com busca em tempo real
        selected_food = st_searchbox(
            search_foods,
            placeholder="Digite para buscar (ignora acentos)...",
            label="🔍 Buscar ingrediente",
            key=f"food_searchbox_{st.session_state.food_search_version}",
            clear_on_submit=False
        )
    
    with col2:
        quantity = st.number_input("Quantidade (g)", min_value=0.0, value=100.0, step=10.0)
    
    with col3:
        st.write("")  # Spacing
        st.write("")  # Spacing
        if st.button("➕ Adicionar", width='stretch'):
            if selected_food and quantity > 0:
                st.session_state.ingredients.append({
                    'name': selected_food,
                    'quantity': quantity
                })
                st.success(f"✅ {selected_food} adicionado!")
                st.rerun()
            else:
                st.error("Selecione um ingrediente e defina a quantidade")
    
    st.divider()
    
    # Ingredients list
    if st.session_state.ingredients:
        st.header("📝 Ingredientes da Receita")
        
        # Recipe name input
        recipe_name = st.text_input("📋 Nome da Receita (opcional)", placeholder="Ex: Bolo de Chocolate")
        
        for idx, ingredient in enumerate(st.session_state.ingredients):
            col1, col2, col3 = st.columns([4, 1, 1])
            with col1:
                st.markdown(f"""
                    <div class="ingredient-item">
                        <b>{ingredient['name']}</b> - {ingredient['quantity']}g
                    </div>
                """, unsafe_allow_html=True)
            with col2:
                if st.button("✏️ Editar", key=f"edit_{idx}"):
                    st.session_state.editing_ingredient = idx
                    st.rerun()
            with col3:
                if st.button("🗑️", key=f"remove_{idx}"):
                    st.session_state.ingredients.pop(idx)
                    st.session_state.nutrition_data = None
                    if 'editing_ingredient' in st.session_state:
                        del st.session_state.editing_ingredient
                    st.rerun()
        
        # Edit ingredient modal
        if 'editing_ingredient' in st.session_state:
            idx = st.session_state.editing_ingredient
            if idx < len(st.session_state.ingredients):
                st.info(f"✏️ Editando: **{st.session_state.ingredients[idx]['name']}**")
                
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    new_quantity = st.number_input(
                        "Nova quantidade (g)",
                        min_value=0.1,
                        value=float(st.session_state.ingredients[idx]['quantity']),
                        step=10.0,
                        key=f"edit_qty_{idx}"
                    )
                with col2:
                    if st.button("✅ Salvar", key=f"save_edit_{idx}", width='stretch'):
                        st.session_state.ingredients[idx]['quantity'] = new_quantity
                        st.session_state.nutrition_data = None
                        del st.session_state.editing_ingredient
                        st.success("Quantidade atualizada!")
                        st.rerun()
                with col3:
                    if st.button("❌ Cancelar", key=f"cancel_edit_{idx}", width='stretch'):
                        del st.session_state.editing_ingredient
                        st.rerun()
        
        st.divider()
        
        # Portion size and calculation
        st.header("🧮 Calcular Informação Nutricional")
        
        col1, col2, col3 = st.columns([2, 2, 2])
        
        with col1:
            portion_size = st.number_input("Tamanho da Porção (g)", min_value=1.0, value=100.0, step=10.0)
        
        with col2:
            st.write("")  # Spacing
            st.write("")  # Spacing
            if st.button("📊 Calcular Tabela Obrigatória", width='stretch'):
                calculate_nutrition(logic, portion_size)
        
        with col3:
            st.write("")  # Spacing
            st.write("")  # Spacing
            if st.button("🔍 Ver Tabela Completa", width='stretch', disabled=st.session_state.nutrition_data is None):
                show_complete_table(logic, portion_size)
        
        # Save and clear buttons
        col1, col2 = st.columns([3, 1])
        
        with col1:
            save_disabled = st.session_state.nutrition_data is None
            if st.button("💾 Salvar Receita", width='stretch', disabled=save_disabled, type="primary"):
                if st.session_state.nutrition_data:
                    total_weight = st.session_state.nutrition_data['total_weight']
                    recipe_id = auth.save_recipe(
                        user['id'],
                        recipe_name if recipe_name else "Receita sem nome",
                        st.session_state.ingredients,
                        portion_size,
                        total_weight
                    )
                    st.success(f"✅ Receita salva com sucesso! (ID: {recipe_id})")
        
        with col2:
            if st.button("🗑️ Limpar Tudo", width='stretch', type="secondary"):
                st.session_state.ingredients = []
                st.session_state.nutrition_data = None
                if 'editing_ingredient' in st.session_state:
                    del st.session_state.editing_ingredient
                st.rerun()
        
        # Display nutrition table
        if st.session_state.nutrition_data:
            display_nutrition_table(st.session_state.nutrition_data, portion_size)

def calculate_nutrition(logic, portion_size):
    """Calculate nutritional information"""
    if not st.session_state.ingredients:
        st.error("Adicione ingredientes antes de calcular!")
        return
    
    total_weight = sum(item['quantity'] for item in st.session_state.ingredients)
    
    if portion_size > total_weight:
        st.error(f"❌ A porção ({portion_size}g) não pode ser maior que o peso total ({total_weight}g)")
        return
    
    recipe_data = logic.calculate_totals(st.session_state.ingredients)
    st.session_state.nutrition_data = recipe_data
    st.success("✅ Cálculo concluído!")

def display_nutrition_table(nutrition_data, portion_size):
    """Display mandatory nutritional information table"""
    st.header("📋 INFORMAÇÃO NUTRICIONAL")
    st.subheader(f"Porção de {portion_size:.0f}g")
    
    # Prepare data for table
    table_data = []
    for nutrient in nutrition_data['mandatory_nutrients']:
        value_per_100g = nutrient['value_100g']
        value_per_portion = (value_per_100g / 100.0) * portion_size
        percent_vd = (nutrient['vd_100g'] / 100.0) * portion_size
        
        formatted_portion = format_value(value_per_portion, nutrient['unit']).replace('.', ',')
        formatted_100g = format_value(value_per_100g, nutrient['unit']).replace('.', ',')
        vd_display = f"{percent_vd:.0f}%" if nutrient['has_vdr'] else "**"
        
        table_data.append({
            "Nutriente": nutrient['name'],
            f"Qtd/Porção ({portion_size:.0f}g)": f"{formatted_portion} {nutrient['unit']}",
            "Qtd/100g": f"{formatted_100g} {nutrient['unit']}",
            "%VD(*)": vd_display
        })
    
    # Display as dataframe with theme-aware styling
    df = pd.DataFrame(table_data)
    styled_df = style_dataframe(df)
    st.dataframe(styled_df, width='stretch', hide_index=True)
    
    st.caption("(*) % Valores Diários de referência com base em uma dieta de 2.000 kcal.")
    st.caption("(**) Valor Diário não estabelecido.")

def show_complete_table(logic, portion_size):
    """Display complete nutritional information"""
    if not st.session_state.nutrition_data:
        st.error("Calcule a tabela primeiro!")
        return
    
    st.header("📊 TABELA NUTRICIONAL COMPLETA")
    st.subheader(f"Porção de {portion_size:.0f}g")
    
    all_nutrients = st.session_state.nutrition_data['all_nutrients']
    
    table_data = []
    for nutrient in all_nutrients:
        value_per_100g = nutrient['value_100g']
        value_per_portion = (value_per_100g / 100.0) * portion_size
        
        formatted_portion = format_value(value_per_portion, nutrient['unit']).replace('.', ',')
        formatted_100g = format_value(value_per_100g, nutrient['unit']).replace('.', ',')
        
        table_data.append({
            "Nutriente": nutrient['name'],
            f"Qtd/Porção ({portion_size:.0f}g)": f"{formatted_portion} {nutrient['unit']}",
            "Qtd/100g": f"{formatted_100g} {nutrient['unit']}"
        })
    
    df = pd.DataFrame(table_data)
    styled_df = style_dataframe(df)
    st.dataframe(styled_df, width='stretch', hide_index=True)

def show_database_editor(logic):
    """Database editor interface (Admin only)"""
    st.header("🗄️ Editor de Base de Dados")
    
    # Back button
    if st.button("⬅️ Voltar para Calculadora"):
        st.session_state.show_edit_mode = False
        st.rerun()
    
    st.divider()
    
    # Editor tabs with CSV upload
    tab1, tab2, tab3, tab4 = st.tabs(["🔍 Buscar e Editar", "➕ Adicionar Novo", "📋 Listar Todos", "📤 Importar CSV"])
    
    with tab1:
        show_edit_food(logic)
    
    with tab2:
        show_add_food(logic)
    
    with tab3:
        show_all_foods(logic)
    
    with tab4:
        show_csv_upload(logic)

def show_edit_food(logic):
    """Edit existing food"""
    st.subheader("Buscar e Editar Ingrediente")
    
    # Buscar todos os alimentos
    all_foods_data = logic.get_all_foods()
    all_foods_names = [food['Descricao_dos_alimentos'] for food in all_foods_data]
    
    # Função de busca que ignora acentos
    def search_foods_edit(searchterm: str):
        if not searchterm or len(searchterm) < 2:
            return []
        
        normalized_search = logic.normalize_text(searchterm)
        results = [
            food for food in all_foods_names
            if normalized_search in logic.normalize_text(food)
        ]
        return results[:15]  # Limitar a 15 resultados
    
    # Searchbox com busca em tempo real
    selected = st_searchbox(
        search_foods_edit,
        placeholder="Digite para buscar (ignora acentos)...",
        label="🔍 Buscar ingrediente para editar",
        key=f"edit_searchbox_{st.session_state.food_search_version}",
        clear_on_submit=False
    )
    
    if selected:
        if st.button("📝 Carregar para Edição"):
            st.session_state.edit_food_name = selected
            st.rerun()
    
    # Show edit form if food is selected
    if st.session_state.edit_food_name:
        st.divider()
        st.subheader(f"Editando: {st.session_state.edit_food_name}")
        
        food_details = logic.get_food_details(st.session_state.edit_food_name)
        
        if food_details:
            # Usar o nome do alimento como parte da key para forçar recriação do formulário
            form_key = f"edit_food_form_{st.session_state.edit_food_name.replace(' ', '_')}"
            
            with st.form(form_key):
                edited_data = {}
                
                # Create columns for better layout
                cols = st.columns(2)
                col_idx = 0
                
                for key, value in food_details.items():
                    friendly_name = FRIENDLY_NAMES.get(key, key)
                    # Adicionar o nome do alimento na key para garantir que os campos sejam únicos
                    field_key = f"edit_{key}_{st.session_state.edit_food_name.replace(' ', '_')}"
                    
                    with cols[col_idx % 2]:
                        if key == 'Numero_do_Alimento':
                            st.text_input(friendly_name, value=value, disabled=True, key=field_key)
                            edited_data[key] = value
                        else:
                            edited_data[key] = st.text_input(friendly_name, value=value, key=field_key)
                    
                    col_idx += 1
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    save_submitted = st.form_submit_button("💾 Salvar Alterações", width='stretch')
                
                with col2:
                    delete_submitted = st.form_submit_button("🗑️ Deletar Ingrediente", width='stretch')
                
                with col3:
                    cancel_submitted = st.form_submit_button("❌ Cancelar", width='stretch')
                
                if save_submitted:
                    # Validar e limpar todos os campos
                    errors = []
                    for key, value in edited_data.items():
                        if isinstance(value, str):
                            # Substituir vírgulas por pontos
                            value = value.replace(',', '.').strip()
                            
                            # Se não for o campo de descrição ou número, validar formato numérico
                            if key not in ['Descricao_dos_alimentos', 'Numero_do_Alimento']:
                                # Aceitar vazio, "-", "Tr", "tr" ou número válido
                                if value and value not in ['-', 'Tr', 'tr', 'TR']:
                                    try:
                                        float(value)
                                    except ValueError:
                                        errors.append(f"{FRIENDLY_NAMES.get(key, key)}: '{value}' não é um número válido")
                            
                            edited_data[key] = value
                    
                    if errors:
                        st.error("❌ Erros de validação:")
                        for error in errors:
                            st.error(f"  • {error}")
                        st.warning("💡 Use apenas números (ex: 2.5), 'Tr' (traço) ou deixe vazio")
                    else:
                        edited_name = edited_data.get('Descricao_dos_alimentos', '').strip()
                        edited_id = edited_data.get('Numero_do_Alimento')

                        if not edited_name:
                            st.error("❌ O campo 'Descrição do Alimento' é obrigatório!")
                        elif logic.food_name_exists(edited_name, exclude_food_id=edited_id):
                            st.error("❌ Já existe um ingrediente com esse nome.")
                        else:
                            edited_data['Descricao_dos_alimentos'] = edited_name
                            success = logic.update_and_save_food(st.session_state.edit_food_name, edited_data)
                            if success:
                                st.success("✅ Ingrediente atualizado com sucesso!")
                                st.session_state.edit_food_name = None
                                refresh_food_search_widgets()
                                st.rerun()
                            else:
                                st.error("❌ Erro ao atualizar ingrediente")
                
                if delete_submitted:
                    food_id = edited_data.get('Numero_do_Alimento')
                    success = logic.delete_and_save_food_by_id(food_id)
                    if success:
                        st.success("✅ Ingrediente deletado com sucesso!")
                        st.session_state.edit_food_name = None
                        refresh_food_search_widgets()
                        st.rerun()
                    else:
                        st.error("❌ Erro ao deletar ingrediente")
                
                if cancel_submitted:
                    st.session_state.edit_food_name = None
                    st.rerun()

def show_add_food(logic):
    """Add new food"""
    st.subheader("Adicionar Novo Ingrediente")
    
    next_id = logic.get_next_food_id()
    
    with st.form("add_food_form"):
        new_data = {}
        
        st.info(f"ID do novo ingrediente: {next_id}")
        new_data['Numero_do_Alimento'] = str(next_id)
        
        # Get all columns
        columns = logic.column_names
        
        # Create columns for better layout
        cols = st.columns(2)
        col_idx = 0
        
        for col_name in columns:
            if col_name == 'Numero_do_Alimento':
                continue
            
            friendly_name = FRIENDLY_NAMES.get(col_name, col_name)
            
            with cols[col_idx % 2]:
                new_data[col_name] = st.text_input(friendly_name, key=f"add_{col_name}")
            
            col_idx += 1
        
        col1, col2 = st.columns(2)
        
        with col1:
            submitted = st.form_submit_button("💾 Salvar Novo Ingrediente", width='stretch')
        
        with col2:
            cancel = st.form_submit_button("❌ Cancelar", width='stretch')
        
        if submitted:
            food_name = new_data.get('Descricao_dos_alimentos', '').strip()
            if not food_name or food_name == '':
                st.error("❌ O campo 'Descrição do Alimento' é obrigatório!")
            elif logic.food_name_exists(food_name):
                st.error("❌ Este ingrediente já existe na base de dados.")
            else:
                # Validar e limpar todos os campos
                errors = []
                for key, value in new_data.items():
                    if isinstance(value, str):
                        # Substituir vírgulas por pontos
                        value = value.replace(',', '.').strip()
                        
                        # Se não for o campo de descrição ou número, validar formato numérico
                        if key not in ['Descricao_dos_alimentos', 'Numero_do_Alimento']:
                            # Aceitar vazio, "-", "Tr", "tr" ou número válido
                            if value and value not in ['-', 'Tr', 'tr', 'TR']:
                                try:
                                    float(value)
                                except ValueError:
                                    errors.append(f"{FRIENDLY_NAMES.get(key, key)}: '{value}' não é um número válido")
                        
                        new_data[key] = value
                
                if errors:
                    st.error("❌ Erros de validação:")
                    for error in errors:
                        st.error(f"  • {error}")
                    st.warning("💡 Use apenas números (ex: 2.5), 'Tr' (traço) ou deixe vazio")
                else:
                    new_data['Descricao_dos_alimentos'] = food_name
                    success = logic.add_and_save_new_food(new_data)
                    if success:
                        st.success(f"✅ Novo ingrediente '{food_name}' adicionado com sucesso!")
                        refresh_food_search_widgets()
                        st.rerun()
                    else:
                        st.error("❌ Erro ao adicionar novo ingrediente")
        
        if cancel:
            st.rerun()

def show_all_foods(logic):
    """List all foods"""
    st.subheader("Todos os Ingredientes")
    
    all_foods = logic.get_all_foods()
    
    if all_foods:
        # Show only relevant columns
        df = pd.DataFrame(all_foods)
        display_columns = ['Numero_do_Alimento', 'Descricao_dos_alimentos', 'Energia_kcal', 'Proteina_g', 'Carboidrato_g', 'Lipideos_g']
        available_columns = [col for col in display_columns if col in df.columns]
        
        styled_df = style_dataframe(df[available_columns])
        st.dataframe(styled_df, width='stretch', hide_index=True)
        st.caption(f"Total: {len(all_foods)} ingredientes")
    else:
        st.warning("Nenhum ingrediente encontrado no banco de dados")

def show_csv_upload(logic):
    """CSV upload interface for admins"""
    st.subheader("📤 Importar Base de Dados do CSV")
    
    # Download current database as CSV
    st.info("💡 **Dica:** Baixe o modelo atual para usar como referência!")
    
    all_foods = logic.get_all_foods()
    if all_foods:
        df_current = pd.DataFrame(all_foods)
        
        # Convert to CSV
        csv_data = df_current.to_csv(index=False, decimal='.')
        
        st.download_button(
            label="📥 Baixar CSV Atual (Modelo)",
            data=csv_data,
            file_name=f"taco_database_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            help="Baixe a base de dados atual para usar como modelo",
            width='stretch'
        )
        
        st.caption(f"✅ Base atual contém {len(all_foods)} ingredientes")
    else:
        st.warning("⚠️ Não há dados para exportar")
    
    st.divider()
    
    # Import mode selection
    import_mode = st.radio(
        "Modo de Importação",
        options=["🔄 Substituir (Deletar tudo e importar)", "➕ Adicionar (Manter existente e adicionar novos)"],
        help="Substituir: Remove todos os dados e importa o CSV. Adicionar: Mantém os dados atuais e adiciona novos."
    )
    
    if "Substituir" in import_mode:
        st.warning("""
            ⚠️ **ATENÇÃO**: Esta ação irá **substituir completamente** a base de dados atual!
            
            Todos os alimentos atuais serão deletados e substituídos pelo conteúdo do CSV.
        """)
    else:
        st.info("""
            ℹ️ **Modo Adicionar**: Os alimentos do CSV serão adicionados à base atual.
            
            Se houver duplicatas (mesmo nome), você poderá escolher qual manter.
        """)
    
    uploaded_file = st.file_uploader("Escolha um arquivo CSV", type=['csv'])
    
    if uploaded_file is not None:
        try:
            # Preview the uploaded data
            df_preview = pd.read_csv(uploaded_file, decimal='.', nrows=5)
            st.subheader("👀 Prévia do Arquivo")
            styled_preview = style_dataframe(df_preview)
            st.dataframe(styled_preview, width='stretch')
            
            # Reset file pointer
            uploaded_file.seek(0)
            
            # Read full CSV
            df_new = pd.read_csv(uploaded_file, decimal='.')
            df_new['Descricao_dos_alimentos'] = df_new['Descricao_dos_alimentos'].str.strip()
            
            st.write(f"**Total de alimentos no CSV:** {len(df_new)}")
            
            # If append mode, check for duplicates
            if "Adicionar" in import_mode:
                # Get existing foods
                existing_foods = logic.get_all_foods()
                df_existing = pd.DataFrame(existing_foods)
                
                if not df_existing.empty:
                    df_existing['Descricao_dos_alimentos'] = df_existing['Descricao_dos_alimentos'].str.strip()
                    
                    # Find duplicates
                    new_names = set(df_new['Descricao_dos_alimentos'].str.lower())
                    existing_names = set(df_existing['Descricao_dos_alimentos'].str.lower())
                    duplicates = new_names.intersection(existing_names)
                    
                    if duplicates:
                        st.warning(f"⚠️ Encontradas **{len(duplicates)}** duplicatas!")
                        
                        # Store duplicate resolution choices
                        if 'duplicate_choices' not in st.session_state:
                            st.session_state.duplicate_choices = {}
                        
                        with st.expander(f"🔍 Resolver {len(duplicates)} Duplicatas", expanded=True):
                            st.write("Para cada alimento duplicado, escolha qual versão manter:")
                            
                            for dup_name_lower in sorted(duplicates):
                                # Find the actual food names (with original case)
                                existing_row = df_existing[df_existing['Descricao_dos_alimentos'].str.lower() == dup_name_lower].iloc[0]
                                new_row = df_new[df_new['Descricao_dos_alimentos'].str.lower() == dup_name_lower].iloc[0]
                                
                                st.divider()
                                st.write(f"**🍽️ {existing_row['Descricao_dos_alimentos']}**")
                                
                                col1, col2, col3 = st.columns([2, 2, 1])
                                
                                with col1:
                                    st.write("**📂 Versão Atual (Banco)**")
                                    st.write(f"Energia: {existing_row.get('Energia_kcal', 'N/A')} kcal")
                                    st.write(f"Proteína: {existing_row.get('Proteina_g', 'N/A')} g")
                                    st.write(f"Carboidrato: {existing_row.get('Carboidrato_g', 'N/A')} g")
                                
                                with col2:
                                    st.write("**📥 Versão Nova (CSV)**")
                                    st.write(f"Energia: {new_row.get('Energia_kcal', 'N/A')} kcal")
                                    st.write(f"Proteína: {new_row.get('Proteina_g', 'N/A')} g")
                                    st.write(f"Carboidrato: {new_row.get('Carboidrato_g', 'N/A')} g")
                                
                                with col3:
                                    choice = st.radio(
                                        "Manter:",
                                        options=["📂 Atual", "📥 Nova"],
                                        key=f"dup_{dup_name_lower}",
                                        label_visibility="visible"
                                    )
                                    st.session_state.duplicate_choices[dup_name_lower] = choice
                        
                        st.info(f"✅ {len(st.session_state.duplicate_choices)} duplicatas configuradas")
                    else:
                        st.success("✅ Nenhuma duplicata encontrada! Todos os alimentos serão adicionados.")
                        st.session_state.duplicate_choices = {}
            
            st.divider()
            
            # Confirm button
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("✅ Confirmar e Importar", type="primary", width='stretch'):
                    with logic.get_connection() as conn:
                        cursor = conn.cursor()
                        
                        # Backup current data
                        cursor.execute("DROP TABLE IF EXISTS alimentos_backup")
                        cursor.execute("CREATE TABLE alimentos_backup AS SELECT * FROM alimentos")
                        
                        if "Substituir" in import_mode:
                            # Replace mode: delete all and import
                            cursor.execute("DELETE FROM alimentos")
                            df_new.to_sql('alimentos', conn, if_exists='append', index=False)
                            conn.commit()
                            st.success(f"✅ Base de dados substituída com {len(df_new)} ingredientes!")
                        
                        else:
                            # Append mode: handle duplicates
                            added_count = 0
                            updated_count = 0
                            skipped_count = 0
                            
                            for idx, row in df_new.iterrows():
                                food_name = row['Descricao_dos_alimentos']
                                food_name_lower = food_name.lower()
                                
                                # Check if it's a duplicate
                                if food_name_lower in st.session_state.duplicate_choices:
                                    choice = st.session_state.duplicate_choices[food_name_lower]
                                    
                                    if "Nova" in choice:
                                        # Update existing record with new data
                                        cursor.execute("""
                                            DELETE FROM alimentos 
                                            WHERE LOWER(Descricao_dos_alimentos) = ?
                                        """, (food_name_lower,))
                                        
                                        # Insert new data
                                        row_dict = row.to_dict()
                                        columns = ', '.join(row_dict.keys())
                                        placeholders = ', '.join(['?' for _ in row_dict])
                                        cursor.execute(f"""
                                            INSERT INTO alimentos ({columns}) 
                                            VALUES ({placeholders})
                                        """, list(row_dict.values()))
                                        updated_count += 1
                                    else:
                                        # Keep existing (skip this one)
                                        skipped_count += 1
                                else:
                                    # Not a duplicate, just add it
                                    row_dict = row.to_dict()
                                    columns = ', '.join(row_dict.keys())
                                    placeholders = ', '.join(['?' for _ in row_dict])
                                    cursor.execute(f"""
                                        INSERT INTO alimentos ({columns}) 
                                        VALUES ({placeholders})
                                    """, list(row_dict.values()))
                                    added_count += 1
                            
                            conn.commit()
                            
                            # Show results
                            st.success("✅ Importação concluída!")
                            col_a, col_b, col_c = st.columns(3)
                            with col_a:
                                st.metric("➕ Adicionados", added_count)
                            with col_b:
                                st.metric("🔄 Atualizados", updated_count)
                            with col_c:
                                st.metric("⏭️ Mantidos", skipped_count)
                        
                        # Reload logic
                        st.session_state.logic._load_column_info()
                        st.session_state.duplicate_choices = {}
                        st.balloons()
            
            with col2:
                if st.button("❌ Cancelar", width='stretch'):
                    st.session_state.duplicate_choices = {}
                    st.rerun()
        
        except Exception as e:
            st.error(f"❌ Erro ao processar arquivo: {str(e)}")
            st.error("Verifique se o arquivo está no formato correto.")
            import traceback
            st.code(traceback.format_exc())

def show_recipe_history(auth, logic, user):
    """Display recipe history for user"""
    st.header("📚 Histórico de Receitas")
    
    # Back button
    if st.button("⬅️ Voltar para Calculadora"):
        st.session_state.show_history = False
        st.rerun()
    
    st.divider()
    
    recipes = auth.get_user_recipes(user['id'], limit=100)
    
    if recipes:
        st.subheader(f"Você tem {len(recipes)} receitas salvas")
        
        for recipe in recipes:
            with st.expander(f"📋 {recipe['recipe_name']} - {recipe['created_at']}"):
                st.write(f"**Porção:** {recipe['portion_size']:.0f}g")
                st.write(f"**Peso Total:** {recipe['total_weight']:.0f}g")
                
                st.write("**Ingredientes:**")
                for ing in recipe['ingredients']:
                    st.write(f"- {ing['name']}: {ing['quantity']}g")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("🔄 Usar esta receita", key=f"use_{recipe['id']}"):
                        st.session_state.ingredients = recipe['ingredients']
                        st.session_state.show_history = False
                        st.session_state.nutrition_data = None
                        st.success("✅ Receita carregada!")
                        st.rerun()
                
                with col2:
                    if st.button("📊 Calcular Nutrientes", key=f"calc_{recipe['id']}"):
                        st.session_state.ingredients = recipe['ingredients']
                        recipe_data = logic.calculate_totals(recipe['ingredients'])
                        st.session_state.nutrition_data = recipe_data
                        display_nutrition_table(recipe_data, recipe['portion_size'])
    else:
        st.info("Você ainda não tem receitas salvas.")
        st.write("Crie uma receita na calculadora e clique em '💾 Salvar Receita' para salvá-la aqui!")

def show_admin_recipes_view(auth, logic):
    """Admin view to see all users' recipes and manage them"""
    st.header("📚 Gerenciar Todas as Receitas (Admin)")
    
    # Back button
    if st.button("⬅️ Voltar para Calculadora"):
        st.session_state.show_admin_recipes = False
        st.rerun()
    
    st.divider()
    
    # Tabs for different views
    tab1, tab2, tab3 = st.tabs(["📊 Estatísticas", "📋 Todas as Receitas", "🗑️ Limpeza em Massa"])
    
    with tab1:
        st.subheader("📊 Estatísticas de Usuários e Receitas")
        
        stats = auth.get_recipe_stats()
        
        if stats:
            # Create DataFrame for better display
            df_stats = pd.DataFrame(stats)
            df_stats.columns = ['ID', 'Usuário', 'Perfil', 'Receitas Salvas', 'Última Receita']
            
            styled_stats = style_dataframe(df_stats)
            st.dataframe(styled_stats, width='stretch', hide_index=True)
            
            # Summary metrics
            col1, col2, col3 = st.columns(3)
            
            with col1:
                total_users = len(stats)
                st.metric("Total de Usuários", total_users)
            
            with col2:
                total_recipes = sum(s['recipe_count'] for s in stats)
                st.metric("Total de Receitas", total_recipes)
            
            with col3:
                avg_recipes = total_recipes / total_users if total_users > 0 else 0
                st.metric("Média por Usuário", f"{avg_recipes:.1f}")
        else:
            st.info("Nenhum usuário cadastrado ainda.")
    
    with tab2:
        st.subheader("📋 Todas as Receitas do Sistema")
        
        # Filter by user
        all_users = auth.get_all_users()
        user_options = ["Todos"] + [f"{u['username']} (ID: {u['id']})" for u in all_users]
        selected_user = st.selectbox("Filtrar por usuário", user_options)
        
        # Get recipes
        if selected_user == "Todos":
            all_recipes = auth.get_all_recipes(limit=200)
        else:
            user_id = int(selected_user.split("ID: ")[1].rstrip(")"))
            all_recipes = auth.get_user_recipes(user_id, limit=200)
        
        if all_recipes:
            st.write(f"**Total de receitas:** {len(all_recipes)}")
            
            for recipe in all_recipes:
                with st.expander(f"📋 [{recipe['username']}] {recipe['recipe_name']} - {recipe['created_at']}"):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.write(f"**Usuário:** {recipe['username']}")
                        st.write(f"**Porção:** {recipe['portion_size']:.0f}g")
                        st.write(f"**Peso Total:** {recipe['total_weight']:.0f}g")
                        
                        st.write("**Ingredientes:**")
                        for ing in recipe['ingredients']:
                            st.write(f"- {ing['name']}: {ing['quantity']}g")
                    
                    with col2:
                        if st.button("🗑️ Deletar", key=f"del_{recipe['id']}", type="secondary"):
                            if auth.delete_recipe(recipe['id']):
                                st.success(f"✅ Receita deletada!")
                                st.rerun()
                            else:
                                st.error("❌ Erro ao deletar")
        else:
            st.info("Nenhuma receita encontrada.")
    
    with tab3:
        st.subheader("🗑️ Limpeza em Massa de Receitas")
        
        st.warning("⚠️ **ATENÇÃO**: Estas ações são permanentes e não podem ser desfeitas!")
        
        st.divider()
        
        # Clear recipes by user
        st.write("### Limpar receitas de um usuário específico")
        
        all_users = auth.get_all_users()
        user_to_clear = st.selectbox(
            "Selecione o usuário",
            options=[f"{u['username']} (ID: {u['id']})" for u in all_users],
            key="user_clear_select"
        )
        
        if st.button("🗑️ Limpar Receitas deste Usuário", type="secondary"):
            user_id = int(user_to_clear.split("ID: ")[1].rstrip(")"))
            count = auth.clear_user_recipes(user_id)
            st.success(f"✅ {count} receitas deletadas do usuário!")
            st.rerun()
        
        st.divider()
        
        # Clear all recipes
        st.write("### Limpar TODAS as receitas do sistema")
        
        st.error("🚨 **PERIGO**: Esta ação irá deletar TODAS as receitas de TODOS os usuários!")
        
        confirm_text = st.text_input(
            "Digite 'DELETAR TUDO' para confirmar",
            key="confirm_delete_all"
        )
        
        if st.button("🚨 DELETAR TODAS AS RECEITAS", type="secondary", disabled=confirm_text != "DELETAR TUDO"):
            count = auth.clear_all_recipes()
            st.success(f"✅ {count} receitas deletadas do sistema!")
            st.balloons()
            st.rerun()

def show_user_management(auth, logic):
    """User management interface for admins"""
    st.header("👥 Gerenciar Usuários")
    
    # Back button
    if st.button("⬅️ Voltar para Calculadora"):
        st.session_state.show_user_management = False
        st.rerun()
    
    st.divider()
    
    # Tabs for different actions
    tab1, tab2, tab3 = st.tabs(["📋 Lista de Usuários", "➕ Criar Usuário", "🔧 Editar/Deletar"])
    
    with tab1:
        st.subheader("📋 Todos os Usuários do Sistema")
        
        all_users = auth.get_all_users()
        
        if all_users:
            # Create DataFrame for display
            df_users = pd.DataFrame(all_users)
            
            # Format columns
            display_df = df_users[['id', 'username', 'role', 'created_at', 'last_login']].copy()
            display_df.columns = ['ID', 'Usuário', 'Perfil', 'Criado em', 'Último Login']
            
            # Add emoji to role
            display_df['Perfil'] = display_df['Perfil'].apply(
                lambda x: '🔧 Admin' if x == 'admin' else '👤 Usuário'
            )
            
            styled_display = style_dataframe(display_df)
            st.dataframe(styled_display, width='stretch', hide_index=True)
            
            # Statistics
            st.divider()
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total de Usuários", len(all_users))
            
            with col2:
                admin_count = sum(1 for u in all_users if u['role'] == 'admin')
                st.metric("Administradores", admin_count)
            
            with col3:
                user_count = sum(1 for u in all_users if u['role'] == 'user')
                st.metric("Usuários Normais", user_count)
            
            # Get recipe statistics
            st.divider()
            st.subheader("📊 Estatísticas de Receitas por Usuário")
            
            stats = auth.get_recipe_stats()
            if stats:
                df_stats = pd.DataFrame(stats)
                df_stats.columns = ['ID', 'Usuário', 'Perfil', 'Receitas', 'Última Receita']
                df_stats['Perfil'] = df_stats['Perfil'].apply(
                    lambda x: '🔧 Admin' if x == 'admin' else '👤 Usuário'
                )
                styled_stats = style_dataframe(df_stats)
                st.dataframe(styled_stats, width='stretch', hide_index=True)
        else:
            st.info("Nenhum usuário cadastrado.")
    
    with tab2:
        st.subheader("➕ Criar Novo Usuário")
        
        with st.form("create_user_form"):
            new_username = st.text_input("Nome de Usuário", placeholder="Digite o nome de usuário")
            new_password = st.text_input("Senha", type="password", placeholder="Digite a senha")
            new_password_confirm = st.text_input("Confirmar Senha", type="password", placeholder="Digite a senha novamente")
            new_role = st.selectbox("Perfil", options=["user", "admin"], format_func=lambda x: "🔧 Administrador" if x == "admin" else "👤 Usuário Normal")
            
            col1, col2 = st.columns(2)
            
            with col1:
                submitted = st.form_submit_button("✅ Criar Usuário", width='stretch')
            
            with col2:
                cancel = st.form_submit_button("❌ Cancelar", width='stretch')
            
            if submitted:
                # Validation
                if not new_username or not new_password:
                    st.error("❌ Preencha todos os campos!")
                elif new_password != new_password_confirm:
                    st.error("❌ As senhas não coincidem!")
                elif len(new_password) < 6:
                    st.error("❌ A senha deve ter pelo menos 6 caracteres!")
                else:
                    try:
                        user_id = auth.create_user(new_username, new_password, new_role)
                        st.success(f"✅ Usuário '{new_username}' criado com sucesso! (ID: {user_id})")
                        st.balloons()
                        st.rerun()
                    except Exception as e:
                        if "UNIQUE constraint failed" in str(e):
                            st.error(f"❌ O usuário '{new_username}' já existe!")
                        else:
                            st.error(f"❌ Erro ao criar usuário: {str(e)}")
            
            if cancel:
                st.rerun()
    
    with tab3:
        st.subheader("🔧 Editar ou Deletar Usuário")
        
        all_users = auth.get_all_users()
        
        if all_users:
            # Select user to edit
            user_options = [f"{u['username']} (ID: {u['id']}) - {'🔧 Admin' if u['role'] == 'admin' else '👤 User'}" for u in all_users]
            selected_user_str = st.selectbox("Selecione o usuário", user_options)
            
            # Extract user ID
            selected_user_id = int(selected_user_str.split("ID: ")[1].split(")")[0])
            selected_user = next(u for u in all_users if u['id'] == selected_user_id)
            
            st.divider()
            
            # Show user info
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Informações do Usuário:**")
                st.write(f"- **ID:** {selected_user['id']}")
                st.write(f"- **Usuário:** {selected_user['username']}")
                st.write(f"- **Perfil:** {'🔧 Admin' if selected_user['role'] == 'admin' else '👤 Usuário'}")
                st.write(f"- **Criado em:** {selected_user['created_at']}")
                st.write(f"- **Último Login:** {selected_user['last_login'] or 'Nunca'}")
            
            with col2:
                # Get user's recipe count
                user_recipes = auth.get_user_recipes(selected_user_id, limit=1000)
                st.write("**Estatísticas:**")
                st.metric("Receitas Salvas", len(user_recipes))
            
            st.divider()
            
            # Change password section
            st.write("### 🔒 Alterar Senha")
            
            with st.form("change_password_form"):
                new_pwd = st.text_input("Nova Senha", type="password", placeholder="Digite a nova senha")
                new_pwd_confirm = st.text_input("Confirmar Nova Senha", type="password", placeholder="Digite a senha novamente")
                
                change_pwd_submit = st.form_submit_button("🔒 Alterar Senha", width='stretch')
                
                if change_pwd_submit:
                    if not new_pwd:
                        st.error("❌ Digite uma nova senha!")
                    elif new_pwd != new_pwd_confirm:
                        st.error("❌ As senhas não coincidem!")
                    elif len(new_pwd) < 6:
                        st.error("❌ A senha deve ter pelo menos 6 caracteres!")
                    else:
                        if auth.change_password(selected_user_id, new_pwd):
                            st.success(f"✅ Senha alterada para o usuário '{selected_user['username']}'!")
                        else:
                            st.error("❌ Erro ao alterar senha!")
            
            st.divider()
            
            # Delete user section
            st.write("### 🗑️ Deletar Usuário")
            
            # Prevent deleting yourself
            current_user = st.session_state.user
            if selected_user_id == current_user['id']:
                st.warning("⚠️ Você não pode deletar seu próprio usuário!")
            else:
                st.error(f"⚠️ **ATENÇÃO**: Esta ação irá deletar permanentemente o usuário '{selected_user['username']}' e todas as suas {len(user_recipes)} receitas!")
                
                confirm_delete = st.text_input(
                    f"Digite '{selected_user['username']}' para confirmar a exclusão:",
                    key="confirm_user_delete"
                )
                
                if st.button("🗑️ DELETAR USUÁRIO", type="secondary", disabled=confirm_delete != selected_user['username']):
                    if auth.delete_user(selected_user_id):
                        st.success(f"✅ Usuário '{selected_user['username']}' deletado com sucesso!")
                        st.rerun()
                    else:
                        st.error("❌ Erro ao deletar usuário!")
        else:
            st.info("Nenhum usuário disponível para edição.")

if __name__ == "__main__":
    main()
