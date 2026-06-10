# -*- coding: utf-8 -*-
# --------------------------------------------
# 项目名称: LLM任务型对话Agent
# 版权所有  ©2025丁师兄大模型
# 生成时间: 2025-05
# --------------------------------------------

import json
import requests
import re
import os
from utils import logger
from config.settings import get_env, get_float_env
from typing import List


THRESHOLD = 0.5
REJECT_URL = get_env("REJECT_URL", required=True)
TIMEOUT = get_float_env("SERVICE_HTTP_TIMEOUT", 5)


def request_reject(query, trace_id):
    headers = {
        "Content-Type":"application/json"
    }
    payload = json.dumps({
        "query": query,
        "thres": THRESHOLD,
        "trace_id": trace_id
    })
    try:
        response = requests.post(
            REJECT_URL,
            headers=headers,
            data=payload,
            timeout=TIMEOUT
        )
        res = response.json()
        text = res["data"]
        logger.info(f"拒识模型的输出：{text}")
    except Exception as e:
        logger.error(f"call reject failed:{e}")
        text = "是"
    return text


if __name__ == '__main__':
    while True:
        query = input("Input:")
        res = request_reject(query, "123")
        print(res)
