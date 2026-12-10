import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import time

# ===============================================================
# CONFIGURACIÓN DE PÁGINA Y ESTILOS
# ===============================================================
st.set_page_config(page_title="Guía de Ondas", layout="wide", initial_sidebar_state="collapsed")

# Inyectar CSS para que coincida con la paleta de la diapositiva
st.markdown("""
<style>
    .stApp {
        background-color: #0b132b;
        color: #ffffff;
    }
    h1, h2, h3 {
        color: #ffffff !important;
        font-family: 'Segoe UI', sans-serif;
    }
    p, label {
        color: #94a3b8 !important;
    }
    .stSlider > div > div > div > div {
        background-color: #38bdf8 !important;
    }
</style>
""", unsafe_allow_html=True)

# ===============================================================
# FÍSICA
# ===============================================================
C = 3e8
a = 22.86e-3  # WR-90
b = 10.16e-3

CMAP = LinearSegmentedColormap.from_list(
    "paper", ["#1e3a8a", "#3b82f6", "#38bdf8", "#a7f3d0", "#fde047", "#f97316"])

def fc_rect(m, n):
    if m == 0 and n == 0:
        return 0
    return (C/2) * np.sqrt((m/a)**2 + (n/b)**2)

def campo_transversal(tipo, X, Y, m, n):
    if tipo == "TE":
        if m == 0 and n == 0:
            return np.zeros_like(X)
        Ex =  (n/b) * np.cos(m*np.pi*X/a) * np.sin(n*np.pi*Y/b)
        Ey = -(m/a) * np.sin(m*np.pi*X/a) * np.cos(n*np.pi*Y/b)
    else:  # TM
        if m == 0 or n == 0:
            return np.zeros_like(X)
        Ex = -(m/a) * np.cos(m*np.pi*X/a) * np.sin(n*np.pi*Y/b)
        Ey = -(n/b) * np.sin(m*np.pi*X/a) * np.cos(n*np.pi*Y/b)
    return np.sqrt(Ex**2 + Ey**2)

def campo_coax(X, Y, r_in, r_out):
    R = np.sqrt(X**2 + Y**2)
    with np.errstate(divide="ignore", invalid="ignore"):
        E = 1.0 / R
    E[(R < r_in) | (R > r_out)] = np.nan
    return E

# ===============================================================
# INTERFAZ
# ===============================================================
st.markdown("<h1 style='text-align: center; margin-bottom: 0;'>⚡ Modos de Propagación en Guía de Onda</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>TE, TM (guía rectangular) y TEM (línea coaxial)</p>", unsafe_allow_html=True)
st.divider()

# --- Panel de Controles ---
col_ctrl, col_status = st.columns([2, 1])

with col_ctrl:
    tipo = st.radio("Tipo de modo:", ["TE", "TM", "TEM"], horizontal=True)
    
    # Deshabilitar sliders si es TEM
    is_tem = (tipo == "TEM")
    m = st.slider("m (medias ondas en x)", 0, 5, 1, disabled=is_tem)
    n = st.slider("n (medias ondas en y)", 0, 5, 0, disabled=is_tem)
    f = st.slider("Frecuencia (GHz)", 1.0, 40.0, 10.0, step=0.5)

with col_status:
    st.markdown("<br>", unsafe_allow_html=True)
    if is_tem:
        st.success("✅ **Modo TEM**\n\nPropaga desde DC. Requiere 2 conductores (coaxial).")
    else:
        no_existe = (tipo == "TE" and m == 0 and n == 0) or (tipo == "TM" and (m == 0 or n == 0))
        if no_existe:
            st.error(f"❌ El modo **{tipo}{m}{n}** NO EXISTE.")
        else:
            fc = fc_rect(m, n) / 1e9
            prop = f > fc
            if prop:
                st.success(f"✅ **PROPAGA**\n\nfc = {fc:.2f} GHz\n\nf = {f:.1f} GHz")
            else:
                st.error(f"❌ **EVANESCENTE**\n\nfc = {fc:.2f} GHz\n\nf = {f:.1f} GHz")

st.divider()

# --- Animación ---
# Usamos un placeholder para actualizar el gráfico sin recargar la página
placeholder = st.empty()
play = st.checkbox("▶ Reproducir animación", value=True)

# Variables de estado para la animación
if 't' not in st.session_state:
    st.session_state.t = 0.0

# Bucle de animación (Streamlit recarga el bloque)
if play:
    st.session_state.t += 0.15
    t = st.session_state.t
else:
    t = st.session_state.t

# --- Generar Gráficos ---
with placeholder.container():
    if is_tem:
        # Gráficos para TEM (Coaxial)
        col1, col2 = st.columns(2)
        
        # 2D Coaxil
        r_in, r_out = 0.3, 1.0
        x = np.linspace(-1, 1, 150)
        y = np.linspace(-1, 1, 150)
        X, Y = np.meshgrid(x, y)
        E = campo_coax(X, Y, r_in, r_out)
        E_anim = E * np.cos(t)
        
        fig2d, ax2d = plt.subplots(figsize=(6, 5), facecolor='#0b132b')
        ax2d.set_facecolor('#0b132b')
        ax2d.set_aspect('equal')
        ax2d.set_title("TEM — |E| radial (1/r)", color='#38bdf8')
        im = ax2d.imshow(E_anim, extent=[-1, 1, -1, 1], cmap=CMAP, origin='lower', vmin=-2, vmax=2)
        
        # Dibujar conductores
        circle_in = plt.Circle((0, 0), r_in, color='#475569', fill=False, lw=2)
        circle_out = plt.Circle((0, 0), r_out, color='#475569', fill=False, lw=2)
        ax2d.add_patch(circle_in)
        ax2d.add_patch(circle_out)
        ax2d.tick_params(colors='#94a3b8')
        
        with col1:
            st.pyplot(fig2d)
            plt.close(fig2d)
            
        # 3D Coaxil
        n_r, n_z = 20, 40
        A = np.linspace(r_in, r_out, n_r)
        z = np.linspace(0, 4, n_z)
        R, Z = np.meshgrid(A, z, indexing="ij")
        r_med = 0.5 * (r_in + r_out)
        E3d = (1.0 / r_med) * np.cos(15 * Z - t * 3)
        
        fig3d = plt.figure(figsize=(6, 5), facecolor='#0b132b')
        ax3d = fig3d.add_subplot(111, projection='3d')
        ax3d.set_facecolor('#0b132b')
        ax3d.plot_surface(Z, R, E3d, cmap=CMAP, linewidth=0, antialiased=True, shade=True, vmin=-1, vmax=1)
        ax3d.set_title("TEM — Onda viajando en Coaxial", color='#38bdf8')
        ax3d.set_xlabel('z', color='#94a3b8')
        ax3d.set_ylabel('r', color='#94a3b8')
        ax3d.set_zlabel('|E|', color='#94a3b8')
        ax3d.tick_params(colors='#94a3b8')
        ax3d.xaxis.pane.fill = False
        ax3d.yaxis.pane.fill = False
        ax3d.zaxis.pane.fill = False
        
        with col2:
            st.pyplot(fig3d)
            plt.close(fig3d)

    else:
        # Gráficos para TE / TM
        no_existe = (tipo == "TE" and m == 0 and n == 0) or (tipo == "TM" and (m == 0 or n == 0))
        
        if no_existe:
            st.warning("Selecciona un modo válido para ver los gráficos.")
        else:
            col1, col2 = st.columns(2)
            fc = fc_rect(m, n)
            f_hz = f * 1e9
            propaga = f_hz > fc
            
            # 2D
            res_x, res_y = 100, 50
            x2 = np.linspace(0, a, res_x)
            y2 = np.linspace(0, b, res_y)
            X2, Y2 = np.meshgrid(x2, y2)
            E2 = campo_transversal(tipo, X2, Y2, m, n)
            E2n = E2 / (np.max(E2) + 1e-12)
            E2_anim = E2n * np.cos(t)
            
            fig2d, ax2d = plt.subplots(figsize=(6, 4), facecolor='#0b132b')
            ax2d.set_facecolor('#0b132b')
            ax2d.set_title(f"{tipo}{m}{n} — Patrón transversal", color='#38bdf8')
            ax2d.imshow(E2_anim, extent=[0, a*1000, 0, b*1000], origin='lower', cmap=CMAP, vmin=-1, vmax=1, aspect='auto')
            ax2d.set_xlabel("x (mm)", color='#94a3b8')
            ax2d.set_ylabel("y (mm)", color='#94a3b8')
            ax2d.tick_params(colors='#94a3b8')
            
            with col1:
                st.pyplot(fig2d)
                plt.close(fig2d)
                
            # 3D
            z_vec = np.linspace(0, 4, 40)
            if propaga:
                kz = 15 * np.sqrt(1 - (fc/f_hz)**2)
                wave = np.cos(kz * z_vec - t * 3)
            else:
                wave = np.exp(-2.5 * z_vec) * np.cos(t)
                
            perfil_x = E2n[res_y//2, :]
            perfil_x_interp = np.interp(np.linspace(0, 1, 20), np.linspace(0, 1, res_x), perfil_x)
            Z3d = np.outer(perfil_x_interp, wave)
            
            fig3d = plt.figure(figsize=(6, 5), facecolor='#0b132b')
            ax3d = fig3d.add_subplot(111, projection='3d')
            ax3d.set_facecolor('#0b132b')
            X3d, Z3d_mesh = np.meshgrid(z_vec, np.linspace(0, 1, 20))
            ax3d.plot_surface(X3d, Z3d_mesh, Z3d, cmap=CMAP, linewidth=0, antialiased=True, shade=True, vmin=-1, vmax=1)
            ax3d.set_title(f"{tipo}{m}{n} — |E| a lo largo de la guía", color='#38bdf8')
            ax3d.set_xlabel('z', color='#94a3b8')
            ax3d.set_ylabel('x', color='#94a3b8')
            ax3d.set_zlabel('|E|', color='#94a3b8')
            ax3d.tick_params(colors='#94a3b8')
            ax3d.xaxis.pane.fill = False
            ax3d.yaxis.pane.fill = False
            ax3d.zaxis.pane.fill = False
            
            with col2:
                st.pyplot(fig3d)
                plt.close(fig3d)

# Forzar la actualización automática
if play:
    time.sleep(0.1)
    st.rerun()