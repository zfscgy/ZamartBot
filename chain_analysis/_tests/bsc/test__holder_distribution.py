import asyncio

from chain_analysis.functions.holder_distribution import plot_token_distribution


async def _main():
    result = await plot_token_distribution("bsc", "0xe2c53b5e55beca05d008ae7ecd6a29fb0e4e4444")
    print(result)


if __name__ == "__main__":
    asyncio.run(_main())
