#!/usr/bin/env python3
"""
小程序单设计UI组图生成 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --requirement "一个厨艺和美食分享微信小程序"

功能：深度解析需求，通过单画布排版坐标逻辑、全局样式锁定及精准英文提示词，
在单一图像内直接生成包含多个UI界面的完整小程序设计稿组图。

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse


def execute_task(
    raw_requirement: str,
    layout_preference: str = "3列网格排列",
    aspect_ratio: str = "4:3",
    brand_style_preference: str = "主色#1890ff，现代简约风格",
    mode: str = "async"
) -> dict:
    """
    执行小程序单设计UI组图生成任务

    Args:
        raw_requirement: 用户关于小程序UI组图生成的自然语言需求描述（必填），
                         包含业务类型、所需界面列表、排版偏好等
        layout_preference: 用户指定的排版偏好（如3列网格排列、横向排列等），
                           无指定时系统自动采用等距网格布局
        aspect_ratio: 最终生成组图的宽高比例，可选 1:1, 3:4, 4:3, 16:9, 9:16
        brand_style_preference: 品牌视觉基础要求（如主色调、风格定位），
                                无指定时系统默认采用 Ant Design / Apple HIG 风格
        mode: 调用模式 async 或 sync

    Returns:
        dict: 包含 showapi_res_body、showapi_res_code 等字段的响应

    Raises:
        ValueError: AppKey 为空时抛出
        Exception: 网络请求失败或 API 业务错误时抛出
    """
    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 构建请求
    url = "https://route.showapi.com/flow/execute/6a3cd3673c51f2c209017efb"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体（raw_requirement 必填，其余为有默认值的可选参数）
    payload = {
        "raw_requirement": raw_requirement,
        "layout_preference": layout_preference,
        "aspect_ratio": aspect_ratio,
        "brand_style_preference": brand_style_preference
    }

    # 3. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 4. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 5. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="小程序单设计UI组图生成 - 执行任务")
    parser.add_argument(
        "--requirement", "-r", required=True,
        help="用户关于小程序UI组图生成的自然语言需求描述（必填）"
    )
    parser.add_argument(
        "--layout-preference", "-l", default="3列网格排列",
        help="排版偏好，如3列网格排列、横向排列等，默认3列网格排列"
    )
    parser.add_argument(
        "--aspect-ratio", "-a", default="4:3",
        choices=["1:1", "3:4", "4:3", "16:9", "9:16"],
        help="组图宽高比，默认4:3"
    )
    parser.add_argument(
        "--brand-style", "-b", default="主色#1890ff，现代简约风格",
        help="品牌视觉基础要求（主色调、风格定位）"
    )
    parser.add_argument(
        "--async", dest="mode", action="store_const", const="async", default="sync",
        help="使用异步模式"
    )

    args = parser.parse_args()

    result = execute_task(
        raw_requirement=args.requirement,
        layout_preference=args.layout_preference,
        aspect_ratio=args.aspect_ratio,
        brand_style_preference=args.brand_style,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()