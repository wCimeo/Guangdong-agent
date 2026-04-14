import re
import json
from typing import Dict, Any, Union

# 正则表达式：线号格式
WIRE_ID_PATTERN = re.compile(r"^\d{1,3}(?:\s?\d{1,3}){0,2}\s?\d{1,3}\.\d{2}$")

# OCR常见模糊映射
FUZZY_MAP = str.maketrans({
    'O': '0', 'o': '0', 'I': '1', 'l': '1'
})

def normalize_wire_number(text: str) -> str:
    """
    清洗线号：去除空格，自动补点。
    """
    # 删除所有空格
    cleaned = text.replace(' ', '')
    # 自动补点：8位数字且无小数点
    if cleaned.isdigit() and len(cleaned) == 8:
        cleaned = cleaned[:-2] + '.' + cleaned[-2:]
    return cleaned

def fuzzy_replace(text: str) -> str:
    """
    OCR模糊修正，仅作用于数字序列。
    """
    return text.translate(FUZZY_MAP)

def classify_label(text: str) -> str:
    """
    分类：reference/location/wire_id/unknown
    """
    if text.startswith('='):
        return 'reference'
    elif text.startswith('+'):
        return 'location'
    elif WIRE_ID_PATTERN.match(text):
        return 'wire_id'
    else:
        return 'unknown'

def process_label(raw: str) -> Dict[str, Any]:
    """
    主处理逻辑，输入原始字符串，输出结构化结果。
    """
    original_text = raw
    # 预处理：去除首尾空白
    text = raw.strip()
    # OCR模糊修正
    fuzzy_text = fuzzy_replace(text)
    # 线号归一化
    normalized_text = normalize_wire_number(fuzzy_text)
    # 分类
    label_type = classify_label(normalized_text)
    # 置信度评估
    confidence_score = 1.0 if label_type != 'unknown' else 0.5
    return {
        'original_text': original_text,
        'normalized_text': normalized_text,
        'label_type': label_type,
        'confidence_score': confidence_score
    }

def process_input(data: Union[str, Dict[str, Any]]) -> Dict[str, Any]:
    """
    支持字符串或JSON对象输入。
    """
    if isinstance(data, str):
        return process_label(data)
    elif isinstance(data, dict):
        raw = data.get('raw_text', '')
        return process_label(raw)
    else:
        raise ValueError('Unsupported input type')

def main():
    # 示例1：950984 .01
    example1 = '950984 .01'
    result1 = process_input(example1)
    print('示例1:', json.dumps(result1, ensure_ascii=False, indent=2))

    # 示例2：=32/21.8
    example2 = '=32/21.8'
    result2 = process_input(example2)
    print('示例2:', json.dumps(result2, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
