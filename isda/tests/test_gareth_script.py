# This is a sample Python script.
from pprint import pprint

import pandas as pd
import uuid

from isda.imm import imm_date_vector
from datetime import date, datetime

from isda.isda import compute_isda_upfront
from isda.isda import compute_isda_all_in_one
from isda.isda import cds_all_in_one
from pandas._libs.tslibs.offsets import BDay


def add_tenor(dt, tenor):
    if tenor.endswith('M'):
        return dt + pd.DateOffset(months=int(tenor[:-1])) + BDay() - BDay()
    elif tenor.endswith('Y'):
        return dt + pd.DateOffset(years=int(tenor[:-1])) + BDay() - BDay()


def isda_example():

    is_rofr = 1
    swap_rates = [
        0.043560,
        0.042613,
        0.042023,
        0.040432,
        0.038110,
        0.034835,
        0.034015,
        0.034103,
        0.034520,
        0.035110,
        0.035760,
        0.036393,
        0.037018,
        0.037613,
        0.038673,
        0.039863,
        0.040813,
        0.040858,
        0.040500,
    ]

    swap_tenors = [
        "1M",
        "2M",
        "3M",
        "6M",
        "1Y",
        "2Y",
        "3Y",
        "4Y",
        "5Y",
        "6Y",
        "7Y",
        "8Y",
        "9Y",
        "10Y",
        "12Y",
        "15Y",
        "20Y",
        "25Y",
        "30Y",
    ]


    swap_maturities = [
        add_tenor(date(2025, 8, 19), t) for t in swap_tenors
    ]
    swap_maturities = [
        dt.strftime('%d/%m/%Y') for dt in swap_maturities
    ]

    # economics of trade 1% fixed coupon
    coupon = 500.0
    trade_date = '15/08/2025'
    settle_date = '20/08/2025'
    accrual_start_date = '20/06/2025'
    maturity_date = '20/09/2030'
    notional = 100.0
    is_buy_protection = 0  # only ever buy or sell protection!
    verbose = 0

    swapFixedDayCountConvention = 'ACT/360'
    swapFloatingDayCountConvention = 'ACT/360'
    swapFixedPaymentFrequency = '1Y'
    swapFloatingPaymentFrequency = '1Y'

    unique_filename = str(uuid.uuid4())
    holiday_filename = f'{unique_filename}.dat'
    holiday_list = [16010101, 20180320]


    def save_to_file(*holiday_list):
        with open(holiday_filename, mode='wt', encoding='utf-8') as myfile:
            for lines in holiday_list:
                myfile.write('\n'.join(str(line) for line in lines))
                myfile.write('\n')


    # just for measuring performance

    save_to_file(holiday_list)

    wall_time_list = list()
    recovery_rate = 0.4
    credit_spread = 775 / 10000.0

    #
    # compute the upfront clean & dirty from spread
    #

    f = compute_isda_upfront(trade_date,
                             maturity_date,
                             accrual_start_date,
                             settle_date,
                             recovery_rate,
                             coupon,
                             notional,
                             is_buy_protection,
                             swap_rates,
                             swap_tenors,
                             credit_spread,
                             is_rofr,
                             holiday_filename,
                             swapFloatingDayCountConvention,
                             swapFixedDayCountConvention,
                             swapFixedPaymentFrequency,
                             swapFloatingPaymentFrequency,
                             verbose)

    upfront_charge_dirty, upfront_charge_clean, accrued_interest, status, duration_in_milliseconds = f

    print(f"credit_spread {credit_spread * 10000.:,.2f} "
          f"recovery_rate {recovery_rate:,.2f} "
          f"accrued {accrued_interest * 1e6:,.2f} "
          f"clean_settlement_amount {upfront_charge_clean * 1e6:,.2f} "
          f"dirty_settlement_amount: {upfront_charge_dirty * 1e6:,.2f} ")


    out = compute_isda_all_in_one(trade_date,
                                  maturity_date,
                                  accrual_start_date,
                                  settle_date,
                                  recovery_rate,
                                  coupon,
                                  notional,
                                  is_buy_protection,
                                  swap_rates,
                                  swap_tenors,
                                  credit_spread,
                                  is_rofr,
                                  holiday_filename,
                                  swapFloatingDayCountConvention,
                                  swapFixedDayCountConvention,
                                  swapFixedPaymentFrequency,
                                  swapFloatingPaymentFrequency,
                                  verbose)

    (
        upfront_charge_dirty,
        upfront_charge_clean,
        accrued_interest,
        cs01,
        dv01,
        dv01_alt,
        rec_risk,
        one,
        time_taken,
    ) = out

    print()
    print(f"upfront (dirty) {upfront_charge_dirty * 1e6:,.0f} ")
    print(f"upfront (clean) {upfront_charge_clean * 1e6:,.0f} ")
    print(f"accrued interest {accrued_interest * 1e6:,.0f} ")
    print(f"CS01     {cs01 * 1e6:,.2f} ")
    print(f"IR DV01  {dv01 * 1e6:,.2f} ")
    print(f"IR DV01  {dv01_alt * 1e6:,.2f} ")
    print(f"Rec risk {rec_risk * 1e6:,.2f} ")
    print()


    print(-8785945+8831113)


"""
self.swap_rates = [-0.00369, -0.00340, -0.00329, -0.00271, -0.00219, -0.00187, -0.00149, 0.000040, 0.00159,
                   0.00303, 0.00435, 0.00559, 0.00675, 0.00785, 0.00887]
self.swap_tenors = ['1M', '2M', '3M', '6M', '9M', '1Y', '2Y', '3Y', '4Y', '5Y', '6Y', '7Y', '8Y', '9Y', '10Y']
self.swap_maturity_dates = ['12/2/2018', '12/3/2018', '10/4/2018', '10/07/2018', '10/10/2018', '10/1/2019'
    , '10/01/2020', '10/1/2021', '10/1/2022', '10/1/2023', '10/1/2024', '10/1/2025', '10/1/2026', '10/01/2027'
    , '10/01/2028']

# spread curve download from markit
self.credit_spreads = [ 0.00081, 0.0009, 0.00181, 0.00293, 0.00439, 0.00613, 0.00923, 0.01119]
self.credit_spread_tenors = ['6M', '1Y', '2Y', '3Y', '4Y', '5Y', '7Y', '10Y']


self.recovery_rate = 0.40000
self.coupon = 100.0
self.trade_date = '12/12/2014'
self.effective_date = '13/12/2014'
self.accrual_start_date = '20/9/2014'
self.maturity_date = '20/12/2019'
self.notional = 70.0
self.is_buy_protection = 1  # only ever buy or sell protection!
self.verbose = 0

# It looks like this is the "valuation date". 
# It's about 1 month before the 1M swap maturity date.
self.sdate = datetime.datetime(2018, 1, 8)
self.value_date = self.sdate.strftime('%d/%m/%Y')
self.verbose = 0
self.is_buy_protection = 0

# used to generate and shock roll dataset
self.spread_roll_tenors = ['1Y','1D', '-1D', '-1W', '-1M', '-6M', '-1Y']
self.scenario_shifts = [-10, 0, 10]

# These are all in the future relative to `sdate`, 0.5y, 1y, 2y, etc.
# They fall on typical CDS roll dates, June and December 20th.
self.imm_dates = [f[1] for f in imm_date_vector(start_date=self.sdate, tenor_list=self.tenor_list)]

"""


def example1():
    swap_rates = [-0.00369, -0.00340, -0.00329, -0.00271, -0.00219, -0.00187, -0.00149, 0.000040, 0.00159,
                       0.00303, 0.00435, 0.00559, 0.00675, 0.00785, 0.00887]
    swap_tenors = ['1M', '2M', '3M', '6M', '9M', '1Y', '2Y', '3Y', '4Y', '5Y', '6Y', '7Y', '8Y', '9Y', '10Y']
    swap_maturity_dates = ['12/2/2018', '12/3/2018', '10/4/2018', '10/07/2018', '10/10/2018', '10/1/2019'
        , '10/01/2020', '10/1/2021', '10/1/2022', '10/1/2023', '10/1/2024', '10/1/2025', '10/1/2026', '10/01/2027'
        , '10/01/2028']

    # spread curve download from markit
    credit_spreads = [0.00137467867844589] * 8
    credit_spread_tenors = ['6M', '1Y', '2Y', '3Y', '4Y', '5Y', '7Y', '10Y']

    recovery_rate = 0.40000
    coupon = 100.0
    trade_date = '12/12/2014'
    effective_date = '13/12/2014'
    accrual_start_date = '20/9/2014'
    maturity_date = '20/12/2019'
    notional = 70.0
    is_buy_protection = 1  # only ever buy or sell protection!
    verbose = 0

    # It looks like this is the "valuation date".
    # It's about 1 month before the 1M swap maturity date.
    sdate = datetime(2018, 1, 8)
    value_date = sdate.strftime('%d/%m/%Y')

    # used to generate and shock roll dataset
    spread_roll_tenors = ['1Y','1D', '-1D', '-1W', '-1M', '-6M', '-1Y']
    scenario_shifts = [-10, 0, 10]

    # These are all in the future relative to `sdate`, 0.5y, 1y, 2y, etc.
    # They fall on typical CDS roll dates, June and December 20th.
    tenor_list = [0.5, 1, 2, 3, 4, 5, 7, 10]
    imm_dates = [f[1] for f in imm_date_vector(start_date=sdate, tenor_list=tenor_list)]

    pprint(
        (trade_date,
         effective_date,
         maturity_date,
         value_date,
         accrual_start_date,
         recovery_rate,
         coupon,
         notional,
         is_buy_protection,
         swap_rates,
         swap_tenors,
         swap_maturity_dates,
         credit_spreads,
         credit_spread_tenors,
         spread_roll_tenors,
         imm_dates,
         scenario_shifts,
         verbose)
    )
    out = cds_all_in_one(
        trade_date,
        effective_date,
        maturity_date,
        value_date,
        accrual_start_date,
        recovery_rate,
        coupon,
        notional,
        is_buy_protection,
        swap_rates,
        swap_tenors,
        swap_maturity_dates,
        credit_spreads,
        credit_spread_tenors,
        spread_roll_tenors,
        imm_dates,
        scenario_shifts,
        verbose,
    )
    pv_dirty, pv_clean, ai, cs01, dv01, duration_in_milliseconds = out[0]
    # pvbp6m, pvbp1y, pvbp2y, pvbp3y, pvbp4y, pvbp5y, pvbp7y, pvbp10y = out[1]
    print(f"PV dirty {pv_dirty * 1e6:,.2f} "
          f"PV clean {pv_clean * 1e6:,.2f} "
          f"accrued {ai * 1e6:,.2f} "
          f"CS01 {cs01 * 1e6:,.2f} "
          f"DV01: {dv01 * 1e6:,.2f} ")
    print()



def example2():
    swap_rates = [
        0.043560,
        0.042613,
        0.042023,
        0.040432,
        0.038110,
        0.034835,
        0.034015,
        0.034103,
        0.034520,
        0.035110,
        0.035760,
        0.036393,
        0.037018,
        0.037613,
        0.038673,
        0.039863,
        0.040813,
        0.040858,
        0.040500,
    ]

    swap_tenors = [
        "1M",
        "2M",
        "3M",
        "6M",
        "1Y",
        "2Y",
        "3Y",
        "4Y",
        "5Y",
        "6Y",
        "7Y",
        "8Y",
        "9Y",
        "10Y",
        "12Y",
        "15Y",
        "20Y",
        "25Y",
        "30Y",
    ]

    swap_maturities = [
        add_tenor(date(2025, 8, 7), t) for t in swap_tenors
    ]
    swap_maturity_dates = [
        dt.strftime('%d/%m/%Y') for dt in swap_maturities
    ]

    # spread curve download from markit
    credit_spreads = [0.00081, 0.0009, 0.00181, 0.00293, 0.00439, 0.00613, 0.00923, 0.01119]
    credit_spread_tenors = ['6M', '1Y', '2Y', '3Y', '4Y', '5Y', '7Y', '10Y']

    recovery_rate = 0.40000
    coupon = 500.0
    trade_date = '12/12/2024'
    effective_date = '13/12/2024'
    accrual_start_date = '20/6/2025'
    maturity_date = '20/12/2026'
    notional = 70.0
    is_buy_protection = 1  # only ever buy or sell protection!
    verbose = 0

    # It looks like this is the "valuation date".
    # It's about 1 month before the 1M swap maturity date.
    sdate = datetime(2025, 8, 14)
    value_date = sdate.strftime('%d/%m/%Y')

    # used to generate and shock roll dataset
    spread_roll_tenors = ['1Y','1D', '-1D', '-1W', '-1M', '-6M', '-1Y']
    scenario_shifts = [-10, 0, 10]

    # These are all in the future relative to `sdate`, 0.5y, 1y, 2y, etc.
    # They fall on typical CDS roll dates, June and December 20th.
    tenor_list = [0.5, 1, 2, 3, 4, 5, 7, 10]
    imm_dates = [f[1] for f in imm_date_vector(start_date=sdate, tenor_list=tenor_list)]

    pprint(
        (trade_date,
         effective_date,
         maturity_date,
         value_date,
         accrual_start_date,
         recovery_rate,
         coupon,
         notional,
         is_buy_protection,
         swap_rates,
         swap_tenors,
         swap_maturity_dates,
         credit_spreads,
         credit_spread_tenors,
         spread_roll_tenors,
         imm_dates,
         scenario_shifts,
         verbose)
    )
    out = cds_all_in_one(
        trade_date,
        effective_date,
        maturity_date,
        value_date,
        accrual_start_date,
        recovery_rate,
        coupon,
        notional,
        is_buy_protection,
        swap_rates,
        swap_tenors,
        swap_maturity_dates,
        credit_spreads,
        credit_spread_tenors,
        spread_roll_tenors,
        imm_dates,
        scenario_shifts,
        verbose,
    )
    pv_dirty, pv_clean, ai, cs01, dv01, duration_in_milliseconds = out[0]
    # pvbp6m, pvbp1y, pvbp2y, pvbp3y, pvbp4y, pvbp5y, pvbp7y, pvbp10y = out[1]
    print('===================================')
    print(f"PV dirty {pv_dirty * 1e6:,.2f} "
          f"PV clean {pv_clean * 1e6:,.2f} "
          f"accrued {ai * 1e6:,.2f} "
          f"CS01 {cs01 * 1e6:,.2f} "
          f"DV01: {dv01 * 1e6:,.2f} ")
    print()



if __name__ == '__main__':
    # isda_example()
    # example1()
    example2()
