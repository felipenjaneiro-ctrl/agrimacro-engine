from typing import Tuple, Dict, Any
from models.data_models import ReportData, DataItem, CMEQuote, Metadata
from datetime import datetime
import json

def _calculate_spreads(quotes: Dict[str, CMEQuote]) -> Dict[str, DataItem]:
    """Calculates the C1-C2 spread for all commodities."""
    spreads: Dict[str, DataItem] = {}
    for symbol, quote in quotes.items():
        c1 = quote.curve.get("C1")
        c2 = quote.curve.get("C2")
        
        if c1 and c2 and c1.value is not None and c2.value is not None:
            spread_value = c1.value - c2.value
            metadata = Metadata(
                source="Calculated (C1-C2 Spread)",
                timestamp=datetime.now(),
                unit=c1.metadata.unit # Use the same unit as the contracts
            )
            spreads[f"{symbol}_C1_C2_SPREAD"] = DataItem(value=spread_value, metadata=metadata)
        else:
            spreads[f"{symbol}_C1_C2_SPREAD"] = DataItem.missing(
                source="Calculated (C1-C2 Spread)",
                unit="Spread"
            )
    return spreads

def _generate_commentary(report_data: ReportData) -> Tuple[str, str]:
    """Generates the text commentary in Portuguese and English."""
    
    # --- Portuguese Commentary ---
    pt_commentary = "### A) Macro Regime\n"
    
    usd_brl = report_data.macro_fx.get("USD_BRL")
    usd_index = report_data.macro_fx.get("USD_INDEX_TW")
    
    if usd_brl and usd_brl.value is not None:
        pt_commentary += f"O câmbio **USD/BRL** fechou em **{usd_brl.value:.4f}** ({usd_brl.metadata.source}). "
    else:
        pt_commentary += "O câmbio USD/BRL não está disponível (DATA GAP). "
        
    if usd_index and usd_index.value is not None:
        pt_commentary += f"O **Índice Dólar** (TWEXB) está em **{usd_index.value:.2f}** ({usd_index.metadata.source}).\n"
    else:
        pt_commentary += "O Índice Dólar não está disponível (DATA GAP).\n"
        
    pt_commentary += "\n### B) Posição dos Especuladores (COT)\n"
    cot_legacy = report_data.cot_positioning.get("Legacy_Net_Spec_Position")
    if cot_legacy and cot_legacy.value is not None:
        pt_commentary += f"A Posição Líquida Especulativa (Legacy) está em **{cot_legacy.value:,.0f} contratos** ({cot_legacy.metadata.source}).\n"
    else:
        pt_commentary += "Dados COT não disponíveis (DATA GAP).\n"
        
    pt_commentary += "\n### C) Spreads e Curvas\n"
    spreads = {k: v for k, v in report_data.calculated_metrics.items() if "SPREAD" in k}
    
    if spreads:
        pt_commentary += "Os spreads C1-C2 mostram:\n"
        for key, item in spreads.items():
            symbol = key.split('_')[0]
            if item.value is not None:
                pt_commentary += f"- **{symbol}**: {item.value:.4f} {item.metadata.unit}\n"
            else:
                pt_commentary += f"- **{symbol}**: N/A (DATA GAP)\n"
    else:
        pt_commentary += "Cálculo de spreads indisponível (DATA GAP).\n"
        
    pt_commentary += "\n### D) AMCI & AG-Risk (Placeholder)\n"
    pt_commentary += "O **AgriMacro Commodity Index (AMCI)** e o **AG-Risk** são métricas proprietárias que serão calculadas aqui para fornecer uma visão consolidada do risco e do momentum do mercado.\n"
    pt_commentary += "Atualmente, estes dados estão em desenvolvimento e serão integrados na próxima fase.\n"
    
    # --- English Commentary ---
    en_commentary = "### A) Macro Regime\n"
    
    if usd_brl and usd_brl.value is not None:
        en_commentary += f"The **USD/BRL** exchange rate closed at **{usd_brl.value:.4f}** ({usd_brl.metadata.source}). "
    else:
        en_commentary += "The USD/BRL exchange rate is not available (DATA GAP). "
        
    if usd_index and usd_index.value is not None:
        en_commentary += f"The **Dollar Index** (TWEXB) is at **{usd_index.value:.2f}** ({usd_index.metadata.source}).\n"
    else:
        en_commentary += "The Dollar Index is not available (DATA GAP).\n"
        
    en_commentary += "\n### B) Speculator Positioning (COT)\n"
    if cot_legacy and cot_legacy.value is not None:
        en_commentary += f"The Net Speculative Position (Legacy) is at **{cot_legacy.value:,.0f} contracts** ({cot_legacy.metadata.source}).\n"
    else:
        en_commentary += "COT data not available (DATA GAP).\n"
        
    en_commentary += "\n### C) Spreads and Curves\n"
    if spreads:
        en_commentary += "The C1-C2 spreads show:\n"
        for key, item in spreads.items():
            symbol = key.split('_')[0]
            if item.value is not None:
                en_commentary += f"- **{symbol}**: {item.value:.4f} {item.metadata.unit}\n"
            else:
                en_commentary += f"- **{symbol}**: N/A (DATA GAP)\n"
    else:
        en_commentary += "Spread calculation unavailable (DATA GAP).\n"
        
    en_commentary += "\n### D) AMCI & AG-Risk (Placeholder)\n"
    en_commentary += "The **AgriMacro Commodity Index (AMCI)** and **AG-Risk** are proprietary metrics that will be calculated here to provide a consolidated view of market risk and momentum.\n"
    en_commentary += "Currently, this data is under development and will be integrated in the next phase.\n"
    
    return pt_commentary, en_commentary

def _generate_market_snapshot_table(quotes: Dict[str, CMEQuote], lang: str) -> str:
    """Generates the Market Snapshot table."""
    
    header_pt = "| Commodity | Fechamento | D/D Change | W/W Change | Unidade |\n|---|---|---|---|---|"
    header_en = "| Commodity | Close | D/D Change | W/W Change | Unit |\n|---|---|---|---|---|"
    
    table = header_pt if lang == 'pt' else header_en
    
    for symbol, quote in quotes.items():
        close_val = f"{quote.front_month_close.value:.4f}" if quote.front_month_close.value is not None else "N/A (DATA GAP)"
        dd_change_val = f"{quote.dd_change.value:.4f}" if quote.dd_change.value is not None else "N/A (DATA GAP)"
        ww_change_val = f"{quote.ww_change.value:.4f}" if quote.ww_change.value is not None else "N/A (DATA GAP)"
        unit = quote.front_month_close.metadata.unit if quote.front_month_close.metadata.unit != "N/A" else "N/A"
        
        # Adjust formatting for integer values like Cocoa
        if symbol == "CC" and quote.front_month_close.value is not None:
            close_val = f"{quote.front_month_close.value:.0f}"
            dd_change_val = f"{quote.dd_change.value:.0f}" if quote.dd_change.value is not None else "N/A (DATA GAP)"
            
        table += f"\n| {symbol} | {close_val} | {dd_change_val} | {ww_change_val} | {unit} |"
        
    return table

def _generate_data_quality_summary(summary: Dict[str, Any], lang: str) -> str:
    """Generates the Data Quality Summary section."""
    
    if lang == 'pt':
        title = "RESUMO DA QUALIDADE DOS DADOS"
        total_label = "Total de Pontos de Dados"
        gap_label = "Contagem de Lacunas de Dados"
        error_label = "Erros de Parsing"
    else:
        title = "DATA QUALITY SUMMARY"
        total_label = "Total Data Points"
        gap_label = "Data Gap Count"
        error_label = "Parsing Errors"
        
    output = f"## {title}\n"
    output += f"{total_label}: {summary['total_data_points']}\n"
    output += f"{gap_label}: {summary['data_gap_count']}\n"
    output += f"{error_label}: {json.dumps(summary['parsing_errors'], indent=2)}\n"
    
    return output

def generate_report_content(report_data: ReportData) -> Tuple[ReportData, Dict[str, Any]]:
    """
    Performs all necessary calculations (spreads, margins, AMCI, AG-Risk, technicals)
    and generates the final report content in both Portuguese and English.
    """
    
    # 1. Calculations
    report_data.calculated_metrics["spreads"] = _calculate_spreads(report_data.commodity_quotes)
    
    # 2. Commentary Generation
    pt_commentary, en_commentary = _generate_commentary(report_data)
    
    # 3. Full Report Generation (Portuguese)
    pt_report = f"# AgriMacro Daily Premium Engine - Relatório Diário\n"
    pt_report += f"**Data do Relatório:** {report_data.report_date.strftime('%Y-%m-%d')}\n"
    pt_report += f"## 1) Market Snapshot\n"
    pt_report += _generate_market_snapshot_table(report_data.commodity_quotes, 'pt')
    pt_report += "\n---\n"
    pt_report += f"## 2) Comentário de Mercado\n"
    pt_report += pt_commentary
    
    # 4. Full Report Generation (English)
    en_report = f"# AgriMacro Daily Premium Engine - Daily Report\n"
    en_report += f"**Report Date:** {report_data.report_date.strftime('%Y-%m-%d')}\n"
    en_report += f"## 1) Market Snapshot\n"
    en_report += _generate_market_snapshot_table(report_data.commodity_quotes, 'en')
    en_report += "\n---\n"
    en_report += f"## 2) Market Commentary\n"
    en_report += en_commentary
    
    # 5. Update ReportData with final content
    report_data.calculated_metrics["pt_report_content"] = pt_report
    report_data.calculated_metrics["en_report_content"] = en_report
    
    # Return the updated report data and a placeholder for any additional metrics
    return report_data, {}
