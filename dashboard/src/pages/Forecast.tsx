
import { useEffect, useState } from 'react'
import type { Language } from '../types'

interface ForecastItem {
  marketplace: string
  sku: string
  historical_days: number
  total_units_sold: number
  average_daily_demand: string
  forecast_7_days: string
  forecast_14_days: string
  forecast_30_days: string
}

interface ForecastResponse {
  total_products: number
  historical_period_days: number
  forecasts: ForecastItem[]
}

type ForecastPeriod = '7' | '14' | '30'

const translations = {
  ru: {
    title: 'Прогноз спроса',
    subtitle: 'Прогнозирование продаж на основе исторических данных за',
    refresh: 'Обновить',
    loading: 'Загрузка прогноза спроса...',
    error: 'Не удалось загрузить прогноз',
    retry: 'Повторить',
    products: 'Товарных позиций',
    historical: 'Исторический период',
    sold: 'Продано за период',
    filteredForecast: 'Прогноз по фильтру',
    days: 'дней',
    search: 'Поиск по SKU...',
    allMarketplaces: 'Все маркетплейсы',
    period7: 'Прогноз на 7 дней',
    period14: 'Прогноз на 14 дней',
    period30: 'Прогноз на 30 дней',
    marketplace: 'Маркетплейс',
    sku: 'SKU',
    historyDays: 'Дней истории',
    totalSold: 'Продано',
    dailyDemand: 'Средний спрос / день',
    forecast7: 'Прогноз на 7 дней',
    forecast14: 'Прогноз на 14 дней',
    forecast30: 'Прогноз на 30 дней',
    empty: 'Данные не найдены',
  },
  en: {
    title: 'Demand Forecast',
    subtitle: 'Sales forecast based on historical data for',
    refresh: 'Refresh',
    loading: 'Loading demand forecast...',
    error: 'Unable to load forecast',
    retry: 'Retry',
    products: 'Product items',
    historical: 'Historical period',
    sold: 'Units sold during period',
    filteredForecast: 'Forecast for filtered items',
    days: 'days',
    search: 'Search by SKU...',
    allMarketplaces: 'All marketplaces',
    period7: '7-day forecast',
    period14: '14-day forecast',
    period30: '30-day forecast',
    marketplace: 'Marketplace',
    sku: 'SKU',
    historyDays: 'Historical days',
    totalSold: 'Units sold',
    dailyDemand: 'Average daily demand',
    forecast7: '7-day forecast',
    forecast14: '14-day forecast',
    forecast30: '30-day forecast',
    empty: 'No data found',
  },
  ar: {
    title: 'توقعات الطلب',
    subtitle: 'توقع المبيعات بناءً على البيانات التاريخية لمدة',
    refresh: 'تحديث',
    loading: 'جارٍ تحميل توقعات الطلب...',
    error: 'تعذر تحميل التوقعات',
    retry: 'إعادة المحاولة',
    products: 'أصناف المنتجات',
    historical: 'الفترة التاريخية',
    sold: 'الوحدات المباعة خلال الفترة',
    filteredForecast: 'التوقع للأصناف المحددة',
    days: 'أيام',
    search: 'البحث حسب SKU...',
    allMarketplaces: 'جميع الأسواق',
    period7: 'توقعات 7 أيام',
    period14: 'توقعات 14 يوماً',
    period30: 'توقعات 30 يوماً',
    marketplace: 'السوق',
    sku: 'رمز SKU',
    historyDays: 'الأيام التاريخية',
    totalSold: 'الوحدات المباعة',
    dailyDemand: 'متوسط الطلب اليومي',
    forecast7: 'توقعات 7 أيام',
    forecast14: 'توقعات 14 يوماً',
    forecast30: 'توقعات 30 يوماً',
    empty: 'لا توجد بيانات',
  },
} satisfies Record<Language, Record<string, string>>

interface ForecastProps {
  language: Language
}

export default function Forecast({ language }: ForecastProps) {
  const t = translations[language]

  const [data, setData] = useState<ForecastResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [marketplace, setMarketplace] = useState('ALL')
  const [period, setPeriod] = useState<ForecastPeriod>('7')

  const numberLocale = language === 'ar' ? 'ar' : language === 'en' ? 'en' : 'ru-RU'

  const loadData = async () => {
    try {
      setLoading(true)
      setError('')

      const response = await fetch('/api/v1/forecast/overview')

      if (!response.ok) {
        throw new Error(`${t.error}: ${response.status}`)
      }

      const result: ForecastResponse = await response.json()
      setData(result)
    } catch (err) {
      setError(err instanceof Error ? err.message : t.error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadData()
  }, [])

  const forecasts = (data?.forecasts ?? []).filter((item) => {
    const matchesSearch = item.sku.toLowerCase().includes(search.toLowerCase())
    const matchesMarketplace =
      marketplace === 'ALL' || item.marketplace === marketplace

    return matchesSearch && matchesMarketplace
  })

  const totalForecast = forecasts.reduce((sum, item) => {
    const value =
      period === '7' ? item.forecast_7_days :
      period === '14' ? item.forecast_14_days :
      item.forecast_30_days

    return sum + Number(value)
  }, 0)

  const formatNumber = (value: string | number) =>
    Number(value).toLocaleString(numberLocale, {
      maximumFractionDigits: 2,
    })

  if (loading) {
    return <div className="operational-page"><p>{t.loading}</p></div>
  }

  if (error) {
    return (
      <div className="operational-page">
        <div className="operational-error">
          <p>{error}</p>
          <button onClick={() => void loadData()}>{t.retry}</button>
        </div>
      </div>
    )
  }

  if (!data) return null

  return (
    <section className="operational-page">
      <div className="operational-header">
        <div>
          <h1>{t.title}</h1>
          <p>
            {t.subtitle} {data.historical_period_days} {t.days}
          </p>
        </div>
        <button className="operational-refresh" onClick={() => void loadData()}>
          {t.refresh}
        </button>
      </div>

      <div className="operational-kpis">
        <div className="operational-kpi">
          <span>{t.products}</span>
          <strong>{data.total_products}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.historical}</span>
          <strong>{data.historical_period_days} {t.days}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.sold}</span>
          <strong>
            {data.forecasts.reduce((sum, item) => sum + item.total_units_sold, 0)
              .toLocaleString(numberLocale)}
          </strong>
        </div>
        <div className="operational-kpi">
          <span>{t.filteredForecast}</span>
          <strong>{formatNumber(totalForecast)}</strong>
        </div>
      </div>

      <div className="operational-toolbar">
        <input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder={t.search}
        />

        <select
          value={marketplace}
          onChange={(event) => setMarketplace(event.target.value)}
        >
          <option value="ALL">{t.allMarketplaces}</option>
          <option value="OZON">Ozon</option>
          <option value="WB">Wildberries</option>
        </select>

        <select
          value={period}
          onChange={(event) => setPeriod(event.target.value as ForecastPeriod)}
        >
          <option value="7">{t.period7}</option>
          <option value="14">{t.period14}</option>
          <option value="30">{t.period30}</option>
        </select>
      </div>

      <div className="operational-table-wrap">
        <table className="operational-table">
          <thead>
            <tr>
              <th>{t.marketplace}</th>
              <th>{t.sku}</th>
              <th>{t.historyDays}</th>
              <th>{t.totalSold}</th>
              <th>{t.dailyDemand}</th>
              <th>{t.forecast7}</th>
              <th>{t.forecast14}</th>
              <th>{t.forecast30}</th>
            </tr>
          </thead>
          <tbody>
            {forecasts.map((item) => (
              <tr key={`${item.marketplace}-${item.sku}`}>
                <td>
                  <span className={`marketplace-badge ${item.marketplace.toLowerCase()}`}>
                    {item.marketplace}
                  </span>
                </td>
                <td><strong>{item.sku}</strong></td>
                <td>{item.historical_days}</td>
                <td>{formatNumber(item.total_units_sold)}</td>
                <td>{formatNumber(item.average_daily_demand)}</td>
                <td className={period === '7' ? 'operational-selected' : ''}>
                  {formatNumber(item.forecast_7_days)}
                </td>
                <td className={period === '14' ? 'operational-selected' : ''}>
                  {formatNumber(item.forecast_14_days)}
                </td>
                <td className={period === '30' ? 'operational-selected' : ''}>
                  {formatNumber(item.forecast_30_days)}
                </td>
              </tr>
            ))}

            {forecasts.length === 0 && (
              <tr>
                <td colSpan={8} className="operational-empty">
                  {t.empty}
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </section>
  )
}

