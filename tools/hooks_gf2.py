"""Hook points of Geneforge 2.exe (Steam build) for gen_hooks.py."""
PATTERNS = [
    ('tok_count', 0x4477a0, 0x447810),   # script token estimate: byte classes
    ('res_start', 0x421a70, 0x421b5a),   # start-up resolution handling
    ('text_width', 0x453b10, 0x453b98),  # text width: byte string -> wide -> GetTextExtentPoint32W
    ('text_draw', 0x453ba0, 0x453d85),   # text drawing: byte string -> wide -> DrawTextW
    ('sprintf', 0x45821f, 0x458279),     # the exe's own sprintf
]
VALUES = [
    ('tok_class', 'tok_count', 'at', 0x4477d5),
    ('tok_digit', 'tok_count', 'at', 0x4477dd),
    ('tok_other', 'tok_count', 'at', 0x4477e4),
    ('tok_letter', 'tok_count', 'at', 0x447805),
    ('res_setting', 'res_start', 'abs', 0x4d8038),
    ('res_keep', 'res_start', 'at', 0x421aff),
    ('res_keep_back', 'res_start', 'at', 0x421b09),
    ('res_done', 'res_start', 'at', 0x421b4b),
    ('width_end', 'text_width', 'at', 0x453b97),
    ('text_width', 'text_width', 'start', 0x453b10),
    ('text_draw', 'text_draw', 'start', 0x453ba0),
    ('draw_end', 'text_draw', 'at', 0x453d84),
    ('sprintf', 'sprintf', 'start', 0x45821f),
]
