# Factory Reallocation and Shipping Optimization

## Run
    pip install -e .
    python scripts/generate_sample_data.py   # skip if you have your own data/orders.csv
    python scripts/train_model.py
    python -m factory_optimizer.recommend
    streamlit run main.py

## Columns needed in orders.csv
order_date, ship_date, ship_mode, city, product, factory, units, sales, cost

## Project structure
    main.py                  Streamlit entry point
    src/factory_optimizer/   Reusable package modules
    scripts/                 Data generation and model training scripts
    data/                    Orders and raw source data
    models/                  Trained model artifact
    requirements.txt         Python dependencies

## Limits
- Sample data is synthetic, so its results prove only that the code works.
- Simulation assumes lead time at a new factory depends on distance in the same way.
- It does not yet include factory capacity, moving cost or profit impact.

## Dashboard features
- Date and city filters
- KPI cards and lead-time/product charts
- Road-distance and minimum-savings what-if controls
- Interactive factory/customer map
- 95th-percentile lead-time and distance alerts
- Ranked recommendations with CSV/Excel exports
- Filtered orders with exception flags and CSV/Excel exports
