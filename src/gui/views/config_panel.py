from PySide6.QtWidgets import (QWidget, QVBoxLayout, QCheckBox, QGroupBox, 
                               QFormLayout, QSpinBox, QLineEdit, QTabWidget, QLabel)

class ConfigPanel(QTabWidget):
    def __init__(self):
        super().__init__()
        self.cleaning_tab = CleaningTab()
        self.quality_tab = QualityTab()
        self.audit_tab = AuditTab()
        self.mapping_tab = MappingTab()
        
        self.addTab(self.mapping_tab, "格式映射")
        self.addTab(self.cleaning_tab, "数据清洗")
        self.addTab(self.quality_tab, "质量控制")
        self.addTab(self.audit_tab, "敏感审计")

    def get_configs(self):
        return {
            "cleaning": self.cleaning_tab.get_config(),
            "quality": self.quality_tab.get_config(),
            "audit": self.audit_tab.get_config(),
            "mapping": self.mapping_tab.get_config()
        }

class MappingTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        self.enable_cb = QCheckBox("启用格式重塑 (转换为 Alpaca 格式)")
        layout.addWidget(self.enable_cb)
        
        group = QGroupBox("字段映射 (输入源字段名)")
        form = QFormLayout()
        
        self.instruction_field = QLineEdit("instruction")
        self.instruction_field.setPlaceholderText("例如: prompt, question")
        form.addRow("Instruction (指令):", self.instruction_field)
        
        self.input_field = QLineEdit("input")
        self.input_field.setPlaceholderText("例如: context")
        form.addRow("Input (输入):", self.input_field)
        
        self.output_field = QLineEdit("output")
        self.output_field.setPlaceholderText("例如: response, answer")
        form.addRow("Output (输出):", self.output_field)
        
        self.system_field = QLineEdit("system")
        self.system_field.setPlaceholderText("例如: system_prompt")
        form.addRow("System (系统提示):", self.system_field)
        
        group.setLayout(form)
        layout.addWidget(group)
        
        layout.addWidget(QLabel("说明: 转换后将仅保留上述4个标准字段，未匹配的字段将为空字符串。"))
        layout.addStretch()
        self.setLayout(layout)

    def get_config(self):
        return {
            "enabled": self.enable_cb.isChecked(),
            "mapping": {
                "instruction": self.instruction_field.text().strip(),
                "input": self.input_field.text().strip(),
                "output": self.output_field.text().strip(),
                "system": self.system_field.text().strip()
            }
        }

class CleaningTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        self.enable_cb = QCheckBox("启用清洗模块")
        layout.addWidget(self.enable_cb)
        
        self.rules_group = QGroupBox("配置")
        form = QFormLayout()
        self.text_fields = QLineEdit("text, content, prompt, response")
        self.text_fields.setPlaceholderText("逗号分隔的字段名")
        form.addRow("目标字段:", self.text_fields)
        
        self.rules_container = QWidget()
        rules_layout = QVBoxLayout()
        self.rule_cbs = {}
        rule_names = {
            "publishing": "移除出版信息", 
            "cip": "移除CIP数据", 
            "front_matter": "移除前置页信息", 
            "service": "移除服务热线", 
            "personnel": "移除人员名单段落",
            "html_tags": "去除HTML标签",
            "url": "URL替换为[URL]",
            "email": "邮箱替换为[EMAIL]",
            "copyright": "移除版权声明",
            "excessive_punct": "规范化重复标点(!!!!->!)"
        }
        for key, name in rule_names.items():
            cb = QCheckBox(name)
            cb.setChecked(True)
            self.rule_cbs[key] = cb
            rules_layout.addWidget(cb)
        self.rules_container.setLayout(rules_layout)
        form.addRow("规则列表:", self.rules_container)
        
        self.rules_group.setLayout(form)
        layout.addWidget(self.rules_group)
        layout.addStretch()
        self.setLayout(layout)

    def get_config(self):
        return {
            "enabled": self.enable_cb.isChecked(),
            "text_fields": [x.strip() for x in self.text_fields.text().split(',') if x.strip()],
            "rules": [k for k, v in self.rule_cbs.items() if v.isChecked()]
        }

class QualityTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        self.enable_cb = QCheckBox("启用质量控制")
        layout.addWidget(self.enable_cb)
        
        group = QGroupBox("过滤参数")
        form = QFormLayout()
        
        self.min_len = QSpinBox()
        self.min_len.setRange(0, 10000)
        self.min_len.setValue(10)
        form.addRow("最小字符数:", self.min_len)
        
        self.max_len = QSpinBox()
        self.max_len.setRange(-1, 10000000)
        self.max_len.setValue(-1)
        self.max_len.setSpecialValueText("无限制")
        form.addRow("最大字符数:", self.max_len)
        
        group.setLayout(form)
        layout.addWidget(group)
        layout.addStretch()
        self.setLayout(layout)

    def get_config(self):
        return {
            "enabled": self.enable_cb.isChecked(),
            "min_len": self.min_len.value(),
            "max_len": self.max_len.value()
        }

class AuditTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        self.enable_cb = QCheckBox("启用敏感信息审计")
        layout.addWidget(self.enable_cb)
        
        self.drop_sensitive = QCheckBox("自动丢弃包含敏感信息的样本")
        layout.addWidget(self.drop_sensitive)
        
        layout.addWidget(QLabel("审计规则默认包含: 手机号, 邮箱, 身份证, 链接等"))
        layout.addStretch()
        self.setLayout(layout)

    def get_config(self):
        return {
            "enabled": self.enable_cb.isChecked(),
            "drop_sensitive": self.drop_sensitive.isChecked()
        }
