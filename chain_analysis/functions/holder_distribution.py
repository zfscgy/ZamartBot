import json
from datetime import datetime
from typing import Dict

import matplotlib.pyplot as plt
# 支持中文显示
import matplotlib

matplotlib.rcParams['font.sans-serif'] = ['SimHei']  # 黑体
matplotlib.rcParams['axes.unicode_minus'] = False    # 正常显示负号


from scrapers.playwright import get_gmgn_page

from scrapers.gmgn.holders import get_holder_distribution
from chain_utils.evm.get_ticker import get_ticker


async def plot_token_distribution(chain: str, token_address: str, save_to: str = None) -> Dict[str, str]:
    page = await get_gmgn_page()
    holder_dist = await get_holder_distribution(page, chain, token_address)
    ticker = get_ticker(chain, token_address)
    # Filter the contract addresses (where the creation_timestamp is zero)
    holder_dist = [d for d in holder_dist if d["wallet_creation_timestamp"] != 0 and d["name"] != "Binance"]
    percentages = [d["percentage"] for d in holder_dist]
    creation_timestamps = [d["wallet_creation_timestamp"] for d in holder_dist]

    if not creation_timestamps:
        raise ValueError("No holder distribution data available")

    min_t = min(creation_timestamps)
    max_t = max(creation_timestamps)

    min_date = datetime.fromtimestamp(min_t)
    max_date = datetime.fromtimestamp(max_t)

    tick_timestamps = []
    tick_labels = []
    for year in range(min_date.year, max_date.year + 1):
        for month in range(1, 12 + 1):
            if (year == min_date.year and month < min_date.month) or (year == max_date.year and month > max_date.month):
                continue
            tick_timestamps.append(datetime(year, month, 1).timestamp())
            if min_date.year != max_date.year and month != 1:
                tick_labels.append(f"{month}")
            else:
                tick_labels.append(f"{year}-{month}")

    plt.hist(creation_timestamps, weights=percentages, bins=100)
    plt.xticks(tick_timestamps, tick_labels)
    plt.xlabel("Wallet Creation Date")
    plt.ylabel("Holding Percentage")

    datetime_now = datetime.now()
    datetime_str = datetime_now.strftime('%Y%m%d_%H%M%S')
    datetime_str_readable = datetime_now.strftime('%Y-%m-%d %H:%M:%S')

    plt.title(f"{ticker} - {datetime_str_readable}")

    save_to = save_to or f".data/chain_analysis/holder_distribution_{chain}_{token_address}__{datetime_str}"

    plt.savefig(save_to + ".png", bbox_inches="tight")
    json.dump(holder_dist, open(save_to + ".json", "w"))

    return {
        "png": save_to + ".png",
        "json": save_to + ".json"
    }
