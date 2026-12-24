#!/usr/bin/env python3
"""Generate per-project Markdown READMEs and ReportLab PDFs for all 20 ROS 2 projects.

Usage:
    python3 scripts/generate_docs_and_pdfs.py
"""

import os
import sys
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
from projects_catalog import PROJECTS  # noqa: E402

DOCS_PROJECTS_DIR = REPO_ROOT / "docs" / "projects"
DOCS_PDF_DIR = REPO_ROOT / "docs" / "pdf"

# Color palette
NAVY = colors.HexColor("#0F172A")
SLATE = colors.HexColor("#334155")
BLUE = colors.HexColor("#0284C7")
LIGHT_BLUE = colors.HexColor("#E0F2FE")
LIGHT_GRAY = colors.HexColor("#F1F5F9")
BORDER_GRAY = colors.HexColor("#CBD5E1")
CODE_BG = colors.HexColor("#F8FAFC")
GREEN_BG = colors.HexColor("#DCFCE7")
GREEN_FG = colors.HexColor("#166534")
AMBER_BG = colors.HexColor("#FEF3C7")
AMBER_FG = colors.HexColor("#92400E")


def make_styles():
    base = getSampleStyleSheet()
    styles = {
        "title": ParagraphStyle(
            "DocTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=colors.white,
            alignment=TA_LEFT,
            spaceAfter=2,
        ),
        "subtitle": ParagraphStyle(
            "DocSubtitle",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=colors.HexColor("#CBD5E1"),
            alignment=TA_LEFT,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11.5,
            leading=15,
            textColor=NAVY,
            spaceBefore=10,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=13,
            textColor=SLATE,
            spaceAfter=4,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.0,
            leading=12.5,
            textColor=SLATE,
            leftIndent=12,
            firstLineIndent=-8,
            spaceAfter=3,
        ),
        "cell": ParagraphStyle(
            "Cell",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.2,
            leading=10.8,
            textColor=SLATE,
        ),
        "cell_bold": ParagraphStyle(
            "CellBold",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.2,
            leading=10.8,
            textColor=NAVY,
        ),
        "cell_header": ParagraphStyle(
            "CellHeader",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.3,
            leading=10.8,
            textColor=colors.white,
        ),
        "code": ParagraphStyle(
            "CodeBlock",
            parent=base["Code"],
            fontName="Courier",
            fontSize=7.4,
            leading=10.0,
            leftIndent=0,
            rightIndent=0,
            firstLineIndent=0,
            textColor=NAVY,
        ),
        "badge_right": ParagraphStyle(
            "BadgeRight",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=12,
            alignment=TA_RIGHT,
        ),
    }
    return styles


def write_project_readme(p: dict) -> Path:
    proj_dir = DOCS_PROJECTS_DIR / p["slug"]
    proj_dir.mkdir(parents=True, exist_ok=True)
    readme_path = proj_dir / "README.md"

    pkg_links = ", ".join(f"[`{pkg}`](../../../src/{pkg})" for pkg in p["packages"])
    exec_list = ", ".join(f"`{e}`" for e in p["executables"])

    pub_rows = (
        "\n".join(f"| `{t}` | `{ty}` | {qos} | {desc} |" for t, ty, qos, desc in p["topics_pub"])
        if p["topics_pub"]
        else "| *(tidak ada topik publish)* | - | - | - |"
    )
    sub_rows = (
        "\n".join(f"| `{t}` | `{ty}` | {qos} | {desc} |" for t, ty, qos, desc in p["topics_sub"])
        if p["topics_sub"]
        else "| *(tidak ada topik subscribe)* | - | - | - |"
    )
    srv_rows = "\n".join(f"| `{s}` | `{ty}` | {desc} |" for s, ty, desc in p["services_actions"])
    param_rows = "\n".join(f"| `{k}` | `{ty}` | `{d}` | {desc} |" for k, ty, d, desc in p["params"])
    nodes_md = "\n".join(f"- `{n}`" for n in p["nodes"])
    cmds_md = "\n".join(p["commands"])
    trouble_md = "\n".join(f"- {item}" for item in p["troubleshooting"])
    fixes_md = "\n".join(f"- {item}" for item in p["audit_fixes"])

    content = f"""# Proyek #{p['num']:02d} — {p['title']}

- **Level**: {p['level']}
- **Status Implementasi**: `{p['status']}`
- **Paket ROS 2**: {pkg_links}
- **Executable / Launch**: {exec_list}
- **Versi PDF**: [{p['slug']}.pdf](../../pdf/{p['slug']}.pdf)

> **Catatan Status**: {p['status_note']}

---

## 1. Tujuan Proyek

{p['summary']}

---

## 2. Arsitektur & Pembagian Beban (Hybrid-Edge)

| Peran Host | Tanggung Jawab |
|---|---|
| **Jetson Nano 4GB** (Edge, ROS 2 Foxy, `ROS_DOMAIN_ID=0`) | {p['jetson_role']} |
| **Docker PC (`root@dimas`)** (Offload Komputasi Berat) | {p['pc_role']} |

---

## 3. Kontrak ROS 2 (Node, Topik, QoS, Service/Action, TF)

### Node Terkait
{nodes_md}

### Topik Publish
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
{pub_rows}

### Topik Subscribe
| Topik | Tipe Pesan | QoS | Deskripsi |
|---|---|---|---|
{sub_rows}

### Service / Action
| Nama | Tipe | Deskripsi |
|---|---|---|
{srv_rows}

### Parameter Utama
| Parameter | Tipe | Default | Deskripsi |
|---|---|---|---|
{param_rows}

### TF2 Frame & Catatan QoS
- **TF Frames**: `{p['tf_frames']}`
- **Catatan QoS**: {p['qos_notes']}

### Graf ROS 2 (ASCII)
```text
{p['graph_ascii']}
```

---

## 4. Langkah Build & Menjalankan

```bash
# Build khusus paket proyek ini (atau seluruh workspace):
cd ~/Documents/ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --packages-select {' '.join(p['packages'])}
source install/setup.bash

# Jalankan & verifikasi:
{cmds_md}
```

### Contoh Output yang Diharapkan
```text
{p['expected_output']}
```

---

## 5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)

{trouble_md}

---

## 6. Hasil Audit & Perbaikan Kode

{fixes_md}

---

## 7. Catatan Sim-to-Real

{p['sim2real_notes']}
"""
    readme_path.write_text(content, encoding="utf-8")
    return readme_path


def _footer_callback(doc_label: str):
    def _draw(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(BORDER_GRAY)
        canvas.setLineWidth(0.5)
        canvas.line(15 * mm, 13 * mm, A4[0] - 15 * mm, 13 * mm)
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(SLATE)
        canvas.drawString(15 * mm, 8.5 * mm, f"ROS 2 Foxy Hybrid-Edge Portfolio (Jetson Nano 4GB + Docker PC) | {doc_label}")
        canvas.drawRightString(A4[0] - 15 * mm, 8.5 * mm, f"Halaman {doc.page}")
        canvas.restoreState()

    return _draw


def _styled_table(data, col_widths, styles):
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER_GRAY),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return tbl


def _code_box(text: str, styles, width_mm: float = 180.0, max_chars: int = 98):
    box = Table([[Preformatted(text, styles["code"], maxLineLength=max_chars)]], colWidths=[width_mm * mm])
    box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
                ("BOX", (0, 0), (-1, -1), 0.6, BORDER_GRAY),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return box


def write_project_pdf(p: dict, styles: dict) -> Path:
    DOCS_PDF_DIR.mkdir(parents=True, exist_ok=True)
    pdf_path = DOCS_PDF_DIR / f"{p['slug']}.pdf"

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=15 * mm,
        rightMargin=15 * mm,
        topMargin=14 * mm,
        bottomMargin=18 * mm,
        title=f"Proyek #{p['num']:02d} - {p['title']}",
        author="ROS 2 Hybrid-Edge Engineering Audit",
    )

    story = []

    # Header banner
    is_verified = p["status"] == "VERIFIED"
    badge_bg = GREEN_BG if is_verified else AMBER_BG
    badge_fg = GREEN_FG if is_verified else AMBER_FG
    badge_style = ParagraphStyle(
        "StatusBadge",
        parent=styles["cell_bold"],
        alignment=TA_RIGHT,
        textColor=badge_fg,
        fontSize=8.5,
    )

    banner = Table(
        [
            [
                Paragraph(f"Proyek #{p['num']:02d}: {escape(p['title'])}", styles["title"]),
                Paragraph(f"STATUS: {escape(p['status'])}", badge_style),
            ],
            [
                Paragraph(
                    f"{escape(p['level'])}  |  Paket: {escape(', '.join(p['packages']))}  |  ROS 2 Foxy (ROS_DOMAIN_ID=0)",
                    styles["subtitle"],
                ),
                Paragraph("", styles["subtitle"]),
            ],
        ],
        colWidths=[138 * mm, 42 * mm],
    )
    banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), NAVY),
                ("BACKGROUND", (1, 0), (1, 0), badge_bg),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("SPAN", (0, 1), (1, 1)),
            ]
        )
    )
    story.append(banner)
    story.append(Spacer(1, 5 * mm))

    # 1. Ringkasan & Status Implementasi
    story.append(Paragraph("1. Tujuan & Status Implementasi Saat Ini", styles["h2"]))
    story.append(Paragraph(escape(p["summary"]), styles["body"]))
    status_box = Table(
        [
            [
                Paragraph("<b>Status Jujur Audit:</b>", styles["cell_bold"]),
                Paragraph(f"<b>{escape(p['status'])}</b> — {escape(p['status_note'])}", styles["cell"]),
            ]
        ],
        colWidths=[35 * mm, 145 * mm],
    )
    status_box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BLUE if is_verified else AMBER_BG),
                ("BOX", (0, 0), (-1, -1), 0.5, BLUE if is_verified else AMBER_FG),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.append(status_box)

    # 2. Arsitektur & Pembagian Beban
    story.append(Paragraph("2. Arsitektur & Pembagian Beban (Jetson Nano vs Docker PC)", styles["h2"]))
    arch_data = [
        [
            Paragraph("Komponen Host", styles["cell_header"]),
            Paragraph("Peran & Batasan Sumber Daya", styles["cell_header"]),
        ],
        [
            Paragraph("<b>Jetson Nano 4GB</b><br/>(ARM64 · Ubuntu 20.04.6<br/>ROS 2 Foxy · ~3.9 GiB RAM)", styles["cell"]),
            Paragraph(escape(p["jetson_role"]), styles["cell"]),
        ],
        [
            Paragraph("<b>Docker PC (root@dimas)</b><br/>(Offload Simulasi &<br/>Komputasi Berat)", styles["cell"]),
            Paragraph(escape(p["pc_role"]), styles["cell"]),
        ],
    ]
    story.append(_styled_table(arch_data, [48 * mm, 132 * mm], styles))

    # 3. Graf ROS 2
    story.append(Paragraph("3. Graf ROS 2: Node, Topik, QoS, & Frame TF2", styles["h2"]))
    story.append(_code_box(p["graph_ascii"], styles))
    story.append(Spacer(1, 3 * mm))

    # Combined Topics/Services table
    iface_rows = [
        [
            Paragraph("Arah / Jenis", styles["cell_header"]),
            Paragraph("Nama Topik / Service", styles["cell_header"]),
            Paragraph("Tipe & QoS", styles["cell_header"]),
            Paragraph("Fungsi", styles["cell_header"]),
        ]
    ]
    for t, ty, qos, desc in p["topics_pub"]:
        iface_rows.append(
            [
                Paragraph("Publish", styles["cell_bold"]),
                Paragraph(escape(t), styles["cell"]),
                Paragraph(f"{escape(ty)}<br/><i>{escape(qos)}</i>", styles["cell"]),
                Paragraph(escape(desc), styles["cell"]),
            ]
        )
    for t, ty, qos, desc in p["topics_sub"]:
        iface_rows.append(
            [
                Paragraph("Subscribe", styles["cell_bold"]),
                Paragraph(escape(t), styles["cell"]),
                Paragraph(f"{escape(ty)}<br/><i>{escape(qos)}</i>", styles["cell"]),
                Paragraph(escape(desc), styles["cell"]),
            ]
        )
    for s, ty, desc in p["services_actions"]:
        if s != "-":
            iface_rows.append(
                [
                    Paragraph("Srv / Action", styles["cell_bold"]),
                    Paragraph(escape(s), styles["cell"]),
                    Paragraph(escape(ty), styles["cell"]),
                    Paragraph(escape(desc), styles["cell"]),
                ]
            )
    story.append(_styled_table(iface_rows, [24 * mm, 44 * mm, 52 * mm, 60 * mm], styles))
    story.append(Spacer(1, 2.5 * mm))

    meta_lines = [
        f"<b>Node / Entry Point:</b> {escape('; '.join(p['nodes']))}",
        f"<b>TF2 Frame Tree:</b> {escape(p['tf_frames'])}",
        f"<b>Catatan QoS & Domain:</b> {escape(p['qos_notes'])} (Wajib <b>ROS_DOMAIN_ID=0</b> pada Jetson Nano & Docker PC.)",
    ]
    for ml in meta_lines:
        story.append(Paragraph(ml, styles["body"]))

    # Parameters table if non-empty
    if p["params"] and p["params"][0][0] != "-":
        param_rows = [
            [
                Paragraph("Parameter", styles["cell_header"]),
                Paragraph("Tipe", styles["cell_header"]),
                Paragraph("Default", styles["cell_header"]),
                Paragraph("Deskripsi", styles["cell_header"]),
            ]
        ]
        for k, ty, d, desc in p["params"]:
            param_rows.append(
                [
                    Paragraph(escape(k), styles["cell_bold"]),
                    Paragraph(escape(ty), styles["cell"]),
                    Paragraph(escape(d), styles["cell"]),
                    Paragraph(escape(desc), styles["cell"]),
                ]
            )
        story.append(_styled_table(param_rows, [38 * mm, 24 * mm, 44 * mm, 74 * mm], styles))

    # 4. Langkah Verifikasi Perintah demi Perintah
    story.append(Paragraph("4. Langkah Build & Verifikasi Perintah demi Perintah", styles["h2"]))
    build_and_run = (
        f"# 1. Cek sintaks Python & build paket:\n"
        f"cd ~/Documents/ros2_ws && source /opt/ros/foxy/setup.bash\n"
        f"colcon build --symlink-install --packages-select {' '.join(p['packages'])}\n"
        f"source install/setup.bash\n\n"
        f"# 2. Jalankan & uji:\n"
        + "\n".join(p["commands"])
    )
    story.append(_code_box(build_and_run, styles))
    story.append(Spacer(1, 2.5 * mm))
    story.append(Paragraph("<b>Contoh Output yang Diharapkan:</b>", styles["body"]))
    story.append(_code_box(p["expected_output"], styles))

    # 5. Troubleshooting
    story.append(Paragraph("5. Troubleshooting (ROS 2 Foxy & Hybrid-Edge)", styles["h2"]))
    for item in p["troubleshooting"]:
        story.append(Paragraph(f"&bull; {escape(item)}", styles["bullet"]))

    # 6. Hasil Audit & Catatan Sim-to-Real
    story.append(Paragraph("6. Hasil Audit Kode & Catatan Sim-to-Real", styles["h2"]))
    for fix in p["audit_fixes"]:
        story.append(Paragraph(f"&bull; <b>Audit/Fix:</b> {escape(fix)}", styles["bullet"]))
    story.append(Spacer(1, 1.5 * mm))
    story.append(Paragraph(f"<b>Catatan Sim-to-Real:</b> {escape(p['sim2real_notes'])}", styles["body"]))

    doc.build(
        story,
        onFirstPage=_footer_callback(f"Proyek #{p['num']:02d} ({', '.join(p['packages'])})"),
        onLaterPages=_footer_callback(f"Proyek #{p['num']:02d} ({', '.join(p['packages'])})"),
    )
    return pdf_path


def write_summary_pdf(styles: dict) -> Path:
    DOCS_PDF_DIR.mkdir(parents=True, exist_ok=True)
    pdf_path = DOCS_PDF_DIR / "RINGKASAN_20_PROYEK.pdf"

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=14 * mm,
        rightMargin=14 * mm,
        topMargin=14 * mm,
        bottomMargin=18 * mm,
        title="Ringkasan 20 Proyek ROS 2 Foxy Hybrid-Edge",
        author="ROS 2 Hybrid-Edge Engineering Audit",
    )
    story = []

    banner = Table(
        [
            [Paragraph("RINGKASAN EKSEKUTIF: 20 PROYEK ROS 2 FOXY HYBRID-EDGE", styles["title"])],
            [
                Paragraph(
                    "Audit, Finalisasi, & Panduan Arsitektur | Jetson Nano 4GB (Edge) + Docker PC root@dimas (Offload) | ROS_DOMAIN_ID=0",
                    styles["subtitle"],
                )
            ],
        ],
        colWidths=[182 * mm],
    )
    banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), NAVY),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story.append(banner)
    story.append(Spacer(1, 5 * mm))

    verified_cnt = sum(1 for p in PROJECTS if p["status"] == "VERIFIED")
    stub_cnt = sum(1 for p in PROJECTS if p["status"] == "STUB/MONITOR")

    story.append(Paragraph("1. Ringkasan Lingkungan & Hasil Audit Workspace", styles["h2"]))
    kpi = Table(
        [
            [
                Paragraph("<b>20 Proyek / 22 Paket</b><br/>2 ament_cmake + 20 ament_python", styles["cell"]),
                Paragraph(f"<b>{verified_cnt} VERIFIED</b><br/>Build + py_compile + smoke-test Jetson", styles["cell"]),
                Paragraph(f"<b>{stub_cnt} STUB/MONITOR</b><br/>Edge siap; stack berat di Docker PC", styles["cell"]),
                Paragraph("<b>62/62 File Python</b><br/>100% lulus py_compile & colcon", styles["cell"]),
            ]
        ],
        colWidths=[45.5 * mm] * 4,
    )
    kpi.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, 0), LIGHT_GRAY),
                ("BACKGROUND", (1, 0), (1, 0), GREEN_BG),
                ("BACKGROUND", (2, 0), (2, 0), AMBER_BG),
                ("BACKGROUND", (3, 0), (3, 0), LIGHT_BLUE),
                ("BOX", (0, 0), (-1, -1), 0.5, BORDER_GRAY),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER_GRAY),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(kpi)
    story.append(Spacer(1, 3 * mm))

    arch_ascii = (
        "[JETSON NANO 4GB | ARM64 | Foxy] <--- LAN/DDS (ROS_DOMAIN_ID=0) ---> [DOCKER PC: root@dimas]\n"
        " * Core & Reactive (#1-#5,#7-#11)     /scan, /camera/* (BestEffort)  * Gazebo + Xacro + URDF\n"
        " * Edge Monitors (#6,#12-#16,#20)     /cmd_vel, /odom, /map (Rel.)   * EKF, SLAM, Nav2 Stack\n"
        " * Logic (#17-#19: Traj/Fleet/SAR)    Action /navigate_to_pose       * MoveIt 2, Fusion, Bag"
    )
    story.append(_code_box(arch_ascii, styles, width_mm=182.0, max_chars=96))

    story.append(Paragraph("2. Matriks Status 20 Proyek ROS 2 (#1 - #20)", styles["h2"]))
    rows = [
        [
            Paragraph("#", styles["cell_header"]),
            Paragraph("Proyek", styles["cell_header"]),
            Paragraph("Paket ROS 2", styles["cell_header"]),
            Paragraph("Status", styles["cell_header"]),
            Paragraph("Topik / Action Kunci", styles["cell_header"]),
        ]
    ]
    for p in PROJECTS:
        key_ifaces = [t for t, _, _, _ in p["topics_pub"][:2]] + [t for t, _, _, _ in p["topics_sub"][:2]]
        if not key_ifaces:
            key_ifaces = [s for s, _, _ in p["services_actions"][:2]]
        rows.append(
            [
                Paragraph(f"{p['num']:02d}", styles["cell_bold"]),
                Paragraph(escape(p["title"]), styles["cell"]),
                Paragraph(escape(", ".join(p["packages"])), styles["cell"]),
                Paragraph(f"<b>{escape(p['status'])}</b>", styles["cell"]),
                Paragraph(escape(", ".join(key_ifaces[:3])), styles["cell"]),
            ]
        )
    story.append(_styled_table(rows, [8 * mm, 52 * mm, 44 * mm, 26 * mm, 52 * mm], styles))

    story.append(PageBreak())
    story.append(Paragraph("3. Sorotan Perbaikan Bug Kritis Selama Audit", styles["h2"]))
    highlights = [
        "Menghapus file duplikat rusak src/turtle_square_circle/controller.py yang menyebabkan kegagalan py_compile.",
        "Memperbaiki bug indentasi kritis di turtle_teleop_safety (safety_filter.py) yang sebelumnya mencegah perintah normal dipublikasikan ke /turtle1/cmd_vel, serta typo rclpy.shutdwon().",
        "Memperbaiki typo field interface ResetLogger.srv ('bool succes' -> 'bool success') agar cocok dengan logger_node.py dan membangun ulang binding rosidl.",
        "Menambahkan launch/tf2_frame_tree.launch.py (format posisional ROS 2 Foxy untuk static_transform_publisher) dan memperbaiki data_files ament index di multi_robot_launch/setup.py.",
        "Menambahkan install(DIRECTORY urdf ...) pada diffbot_description/CMakeLists.txt serta memperbaiki SyntaxError, NameError, dan AttributeError di diffbot_odom_eval, diffbot_wall_follower, diffbot_obstacle_avoidance, diffbot_line_follower, diffbot_pid_controller, diffbot_docking, diffbot_slam_helper, diffbot_nav2_reroute, dan diffbot_sensor_fusion.",
        "Menambahkan guard server_is_ready() & _active serta konversi quaternion yaw yang benar pada diffbot_nav2_patrol.",
        "Menyesuaikan seluruh subscriber sensor (/scan dan /camera/*) ke qos_profile_sensor_data (BestEffort) agar kompatibel lintas Gazebo PC dan Jetson Nano.",
        "Menormalisasi seluruh 22 package.xml & setup.py (dependensi tepat, versi 0.1.0, deskripsi, lisensi MIT).",
    ]
    for h in highlights:
        story.append(Paragraph(f"&bull; {escape(h)}", styles["bullet"]))

    story.append(Paragraph("4. Perintah Cepat Build, Uji, & Standar QoS / ROS_DOMAIN_ID", styles["h2"]))
    quick_cmds = (
        "export ROS_DOMAIN_ID=0\n"
        "source /opt/ros/foxy/setup.bash\n"
        "cd ~/Documents/ros2_ws\n"
        "colcon build --symlink-install\n"
        "source install/setup.bash\n"
        "# Regenerasi README per proyek & seluruh 21 PDF:\n"
        "python3 scripts/generate_docs_and_pdfs.py"
    )
    story.append(_code_box(quick_cmds, styles, width_mm=182.0))

    story.append(Paragraph("5. Checklist Langkah Manual di Docker PC (root@dimas) & Hardware", styles["h2"]))
    manual_steps = [
        "Jalankan container Docker PC dengan '--network host' dan '-e ROS_DOMAIN_ID=0' di subnet LAN yang sama dengan Jetson Nano.",
        "Lengkapi plugin Gazebo (<gazebo> diff_drive, IMU, ray_sensor LiDAR, RGB-D camera) dan tag <inertial> pada overlay simulasi diffbot_description di Docker PC.",
        "Uji end-to-end proyek offload (#6 EKF, #12 SLAM Toolbox, #13-#14 Nav2, #15 Voxel/PointCloud Fusion, #16 MoveIt 2, #20 Domain Randomization + Rosbag Replay) sambil memantau node monitor di Jetson Nano.",
        "Sebelum migrasi ke hardware fisik, verifikasi kalibrasi TF ekstrinsik, arah rotasi roda, batas kecepatan aman (safety_filter), dan watchdog timeout /cmd_vel.",
    ]
    for ms in manual_steps:
        story.append(Paragraph(f"&bull; {escape(ms)}", styles["bullet"]))

    doc.build(
        story,
        onFirstPage=_footer_callback("Ringkasan 20 Proyek ROS 2"),
        onLaterPages=_footer_callback("Ringkasan 20 Proyek ROS 2"),
    )
    return pdf_path


def main():
    styles = make_styles()
    readmes = []
    pdfs = []
    for p in PROJECTS:
        readmes.append(write_project_readme(p))
        pdfs.append(write_project_pdf(p, styles))
    summary_pdf = write_summary_pdf(styles)

    print(f"Generated {len(readmes)} per-project READMEs in {DOCS_PROJECTS_DIR}")
    print(f"Generated {len(pdfs)} project PDFs + 1 summary PDF ({summary_pdf.name}) in {DOCS_PDF_DIR}")


if __name__ == "__main__":
    main()
