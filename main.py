from __future__ import annotations
import myclass

def main():
    '''Main function to execute the program logic.'''
    sheet = myclass.Sheet("./groceries.csv")
    '''infer pd'''

    '''print a data dictionary'''
    sheet.print_data_dictionary()
    '''
    Basic Exploratory Data Analysis (EDA): number of transactions and unique products; basket-size distribution (min/median/95th percentile); top 20 products by frequency.
    '''
    


    print(f"Number of transactions: {sheet.num_transactions()}")
    print(f"Number of unique products: {sheet.num_unique_products()}")
    print(f"Basket size - Min: {sheet.basket_size()[0]}, Median: {sheet.basket_size_median()[1]}, 95th Percentile: {sheet.basket_size_95th_percentile()[2]}")
    print("Top 20 products by frequency:")
    top_products = sheet.top_20_products_by_frequency()
    for product, frequency in top_products.items():
        print(f"{product}: {frequency}")


    '''standardize item names'''
    sheet.lower_case()
    sheet.strip_whitespace()
    sheet.replace_spaces()

    '''remove empty / invalid transactions'''
    sheet.check_empty()
    sheet.check_invalid()
    '''drop baskets with fewer than 2 items'''
    sheet.drop_small_baskets(min_size=2)

    '''create a canonical data dictionary'''
    sheet.save_canonical_data_dictionary("./transactions_clean.parquet")

    sheet.save_price_level("./product_prices.csv")

    '''add up price level and Add a basket total column to the transactions table'''
    sheet.add_up_price()
    sheet.save_transactions_priced("./transactions_priced.csv")  # 替换原 export_price_level

    '''count and show'''
    sheet.count_and_show()

    '''extract top-k frequent itemsets'''
    sheet.topk()

    '''association rules (extended)'''
    sheet.association_rules()

    '''save visualizations'''
    sheet.barchart1()
    sheet.barchart2()
    sheet.heatmap()
    sheet.histogram()
    sheet.network_nx()

if __name__ == "__main__":
    main()