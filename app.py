"""
AI Chart Engine - Main Streamlit Application

From Data to Viz methodology implementation with R visualization
"""

import streamlit as st
import pandas as pd
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from core.file_manager import FileManager
from core.data_analyzer import DataAnalyzer
from core.chart_decision_engine import ChartDecisionEngine
from core.r_executor import RExecutor
from config.settings import MAX_ROWS_FOR_PROCESSING

# Import R templates
from r_templates import single_numeric, two_numeric, time_series, three_numeric
from r_templates import num_cat_single, num_cat_multi, multi_numeric, cat_multi_num


def get_r_code_from_recommendation(recommendation):
    """
    Generate R code from chart recommendation.

    Args:
        recommendation: ChartRecommendation object

    Returns:
        str: Complete R code
    """
    template_name = recommendation.template_name
    chart_type = recommendation.chart_type
    columns = recommendation.columns

    try:
        if template_name == "single_numeric":
            return single_numeric.get_template(chart_type, **columns, title=recommendation.description)

        elif template_name == "two_numeric":
            return two_numeric.get_template(chart_type, **columns, title=recommendation.description)

        elif template_name == "time_series":
            return time_series.get_template(chart_type, **columns, title=recommendation.description)

        elif template_name == "three_numeric":
            return three_numeric.get_template(chart_type, **columns, title=recommendation.description)

        elif template_name == "num_cat_single":
            return num_cat_single.get_template(chart_type, **columns, title=recommendation.description)

        elif template_name == "num_cat_multi":
            return num_cat_multi.get_template(chart_type, **columns, title=recommendation.description)

        elif template_name == "multi_numeric":
            return multi_numeric.get_template(chart_type, **columns, title=recommendation.description)

        elif template_name == "cat_multi_num":
            return cat_multi_num.get_template(chart_type, **columns, title=recommendation.description)

        else:
            raise ValueError(f"Unknown template: {template_name}")

    except Exception as e:
        st.error(f"Template error: {str(e)}")
        return None


def main():
    """Main application"""
    st.set_page_config(
        page_title="AI Chart Engine",
        page_icon="📊",
        layout="wide"
    )

    st.title("📊 AI Chart Engine")
    st.markdown("*From Data to Viz* - Akıllı Veri Görselleştirme Motoru")
    st.markdown("---")

    # Initialize components
    file_manager = FileManager()
    analyzer = DataAnalyzer()
    decision_engine = ChartDecisionEngine()
    r_executor = RExecutor()

    # Sidebar
    st.sidebar.header("📁 Veri Yükleme")
    uploaded_file = st.sidebar.file_uploader(
        "CSV veya Excel dosyası yükleyin",
        type=["csv", "xlsx", "xls"]
    )

    if uploaded_file is None:
        st.info("👈 Lütfen sol panelden bir dosya yükleyin.")
        st.markdown("""
        ### Nasıl Çalışır?

        1. **Veri Yükleyin**: CSV veya Excel dosyanızı yükleyin
        2. **Otomatik Analiz**: Sistem veri tiplerini otomatik tespit eder
        3. **Grafik Önerileri**: "From Data to Viz" metodolojisine göre en uygun grafikleri belirler
        4. **R ile Görselleştirme**: Grafikler R (ggplot2) ile profesyonel kalitede üretilir

        ### Gereksinimler

        - R kurulumu (https://cran.r-project.org/)
        - Gerekli R paketleri: tidyverse, hrbrthemes, viridis, GGally, reshape2
        """)
        return

    # ============================================
    # 1. LOAD FILE
    # ============================================
    try:
        df = file_manager.load_file(uploaded_file)
    except ValueError as e:
        st.error(f"❌ Dosya yüklenemedi: {str(e)}")
        return

    # ============================================
    # 2. DATA PREVIEW
    # ============================================
    st.subheader("📋 Veri Önizleme")
    st.dataframe(df.head(10), use_container_width=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Toplam Satır", len(df))
    with col2:
        st.metric("Toplam Sütun", len(df.columns))
    with col3:
        if len(df) > MAX_ROWS_FOR_PROCESSING:
            st.warning(f"⚠️ Performans için ilk {MAX_ROWS_FOR_PROCESSING} satır kullanılacak")
        else:
            st.success("✅ Tüm veri kullanılacak")

    # ============================================
    # 3. ANALYZE DATA
    # ============================================
    st.subheader("🔍 Veri Analizi")

    with st.spinner("Veri analiz ediliyor..."):
        profile = analyzer.analyze_dataframe(df)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Sayısal Sütunlar:**")
        if profile.numeric_cols:
            st.write(", ".join(profile.numeric_cols))
        else:
            st.write("Yok")

        st.markdown("**Kategorik Sütunlar:**")
        if profile.categorical_cols:
            st.write(", ".join(profile.categorical_cols))
        else:
            st.write("Yok")

    with col2:
        st.markdown("**Tarih Sütunları:**")
        if profile.date_cols:
            st.write(", ".join(profile.date_cols))
        else:
            st.write("Yok")

        st.markdown("**Veri Özellikleri:**")
        st.write(f"- Zaman Serisi: {'Evet' if profile.is_time_series else 'Hayır'}")
        st.write(f"- Sıralı Veri: {'Evet' if profile.has_ordered_data else 'Hayır'}")

    # ============================================
    # 4. CHECK R INSTALLATION
    # ============================================
    st.sidebar.markdown("---")
    st.sidebar.header("⚙️ R Ayarları")

    # Auto-detect R
    r_path = r_executor.find_r_path()

    if not r_path:
        st.sidebar.warning("⚠️ R otomatik olarak bulunamadı")

        manual_path = st.sidebar.text_input(
            "R Path (Rscript.exe)",
            placeholder="C:/Program Files/R/R-4.x.x/bin/Rscript.exe"
        )

        if manual_path:
            r_executor.r_executable = manual_path
            if r_executor.check_r_installation():
                st.sidebar.success(f"✅ R bulundu: {manual_path}")
                r_path = manual_path
            else:
                st.sidebar.error("❌ Girilen path geçersiz!")
                st.stop()
        else:
            st.error("❌ R bulunamadı! Lütfen R'ı kurun veya path'ini belirtin.")
            st.info("📥 R'ı indirin: https://cran.r-project.org/")
            st.stop()
    else:
        r_executor.r_executable = r_path
        st.sidebar.success(f"✅ R bulundu: {r_path}")
        version = r_executor.get_r_version(r_path)
        st.sidebar.info(f"📦 {version}")

    # ============================================
    # 5. DECIDE CHARTS
    # ============================================
    st.subheader("📊 Grafik Önerileri")

    with st.spinner("Grafikler belirleniyor..."):
        recommendations = decision_engine.decide_charts(profile, df)

    if not recommendations:
        st.warning("⚠️ Bu veri seti için uygun grafik bulunamadı.")
        return

    st.success(f"✅ {len(recommendations)} grafik önerisi hazırlandı")

    # ============================================
    # 6. CHART SELECTION UI
    # ============================================
    st.subheader("📊 Grafik Seçimi")
    
    total_recs = len(recommendations)
    st.info(f"Analysis complete! Found {total_recs} possible charts based on your data.")

    # Convert recommendations to a display-friendly format
    rec_data = []
    for i, rec in enumerate(recommendations):
        rec_data.append({
            "Select": i < 10,  # Default select top 10
            "Category": rec.category,
            "Type": rec.chart_type.upper(),
            "Description": rec.description,
            "ID": i
        })
    
    rec_df = pd.DataFrame(rec_data)

    # Allow user to edit selection
    edited_df = st.data_editor(
        rec_df,
        column_config={
            "Select": st.column_config.CheckboxColumn(
                "Seç",
                help="Oluşturulacak grafikleri seçin",
                default=False,
            ),
            "Category": st.column_config.TextColumn("Kategori", disabled=True),
            "Type": st.column_config.TextColumn("Tür", disabled=True),
            "Description": st.column_config.TextColumn("Açıklama", disabled=True),
            "ID": None # Hide ID
        },
        disabled=["Category", "Type", "Description"],
        hide_index=True,
        use_container_width=True,
        height=400
    )

    # Get selected indices
    selected_indices = edited_df[edited_df["Select"]]["ID"].tolist()
    selected_recs = [recommendations[i] for i in selected_indices]

    st.write(f"**{len(selected_recs)}** grafik seçildi.")

    if not st.button("🚀 Grafikleri Oluştur", type="primary"):
        return

    # ============================================
    # 7. GENERATE CHARTS
    # ============================================
    st.subheader("🎨 Grafikler")
    st.markdown("---")

    progress_bar = st.progress(0)
    
    for idx, rec in enumerate(selected_recs, 1):
        # Update progress
        progress_bar.progress(idx / len(selected_recs))
        
        st.markdown(f"### {idx}. {rec.category} - {rec.chart_type.upper()}")
        st.markdown(f"*{rec.description}*")

        # Generate chart
        # with st.spinner(f"{rec.chart_type} oluşturuluyor..."): # Spinner inside loop causes UI jumpiness, reduced to simple status
        status_text = st.empty()
        status_text.text(f"⏳ Oluşturuluyor: {rec.chart_type}...")
        
        try:
            # Prepare data for R
            # Determine which columns to use
            if isinstance(rec.columns.get("numeric_cols"), list):
                # Multi-numeric case
                cols_needed = rec.columns["numeric_cols"]
            else:
                # Single/multiple columns
                cols_needed = [v for v in rec.columns.values() if isinstance(v, str)]

            data_path = file_manager.prepare_data_for_r(df, cols_needed)

            # Generate output filename
            output_filename = file_manager.generate_chart_filename(rec.chart_type, rec.columns)
            output_path = file_manager.get_chart_path(output_filename)

            # Get R code
            r_code = get_r_code_from_recommendation(rec)

            if r_code is None:
                status_text.error("Şablon bulunamadı")
                continue

            # Execute R
            result = r_executor.execute(r_code, data_path, output_path)

            # Display result
            if result.success:
                st.image(output_path, use_column_width=True)
                status_text.caption(f"✅ Başarıyla oluşturuldu ({result.execution_time:.2f}s)")
            else:
                status_text.error(f"❌ Grafik oluşturulamadı: {result.error_message}")
                with st.expander("🐛 R Hata Detayları"):
                    st.code(result.stderr)

        except Exception as e:
            status_text.error(f"❌ Hata: {str(e)}")

        st.markdown("---")
    
    progress_bar.empty()
    st.success("Tüm işlemler tamamlandı!")

    # Cleanup temp files
    file_manager.cleanup_temp_files(older_than_hours=1)


if __name__ == "__main__":
    main()
