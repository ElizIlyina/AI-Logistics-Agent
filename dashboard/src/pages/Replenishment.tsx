
import { useEffect, useState } from 'react'
import type { Language } from '../types'

interface ReplenishmentItem {
  marketplace: string
  sku: string
  available_stock: number
  safety_stock: number
  average_daily_demand: string
  lead_time_days: number
  review_period_days: number
  target_stock: string
  replenishment_quantity: number
}

interface ReplenishmentResponse {
  total_products: number
  products_to_replenish: number
  total_replenishment_quantity: number
  recommendations: ReplenishmentItem[]
}

const translations = {
  ru: {
    title: 'Пополнение запасов',
    subtitle: 'Рекомендации по пополнению на основе спроса и страхового запаса',
    refresh: 'Обновить',
    loading: 'Загрузка рекомендаций...',
    error: 'Не удалось загрузить рекомендации',
    retry: 'Повторить',
    totalProducts: 'Всего товарных позиций',
    required: 'Требуют пополнения',
    totalQuantity: 'Общий объём пополнения',
    search: 'Поиск по SKU...',
    allMarketplaces: 'Все маркетплейсы',
    onlyRequired: 'Только позиции для пополнения',
    marketplace: 'Маркетплейс',
    sku: 'SKU',
    available: 'Доступно',
    safety: 'Страховой запас',
    dailyDemand: 'Средний спрос / день',
    leadTime: 'Срок поставки',
    reviewPeriod: 'Период проверки',
    target: 'Целевой запас',
    recommendation: 'Рекомендуемое пополнение',
    days: 'дн.',
    empty: 'Подходящие позиции не найдены',
    note: 'Это рекомендации системы. Фактическое создание заказов на поставку выполняется отдельно после подтверждения человеком.',
  },
  en: {
    title: 'Inventory Replenishment',
    subtitle: 'Replenishment recommendations based on demand and safety stock',
    refresh: 'Refresh',
    loading: 'Loading replenishment recommendations...',
    error: 'Unable to load replenishment recommendations',
    retry: 'Retry',
    totalProducts: 'Total product items',
    required: 'Items requiring replenishment',
    totalQuantity: 'Total replenishment quantity',
    search: 'Search by SKU...',
    allMarketplaces: 'All marketplaces',
    onlyRequired: 'Show items requiring replenishment only',
    marketplace: 'Marketplace',
    sku: 'SKU',
    available: 'Available',
    safety: 'Safety stock',
    dailyDemand: 'Average daily demand',
    leadTime: 'Lead time',
    reviewPeriod: 'Review period',
    target: 'Target stock',
    recommendation: 'Recommended replenishment',
    days: 'days',
    empty: 'No matching items found',
    note: 'These are system recommendations. Actual purchase orders are created separately after human approval.',
  },
  ar: {
    title: 'إعادة تزويد المخزون',
    subtitle: 'توصيات إعادة التوريد بناءً على الطلب ومخزون الأمان',
    refresh: 'تحديث',
    loading: 'جارٍ تحميل توصيات إعادة التوريد...',
    error: 'تعذر تحميل توصيات إعادة التوريد',
    retry: 'إعادة المحاولة',
    totalProducts: 'إجمالي أصناف المنتجات',
    required: 'أصناف تتطلب إعادة التوريد',
    totalQuantity: 'إجمالي كمية إعادة التوريد',
    search: 'البحث حسب SKU...',
    allMarketplaces: 'جميع الأسواق',
    onlyRequired: 'عرض الأصناف التي تتطلب إعادة التوريد فقط',
    marketplace: 'السوق',
    sku: 'رمز SKU',
    available: 'المتاح',
    safety: 'مخزون الأمان',
    dailyDemand: 'متوسط الطلب اليومي',
    leadTime: 'مدة التوريد',
    reviewPeriod: 'فترة المراجعة',
    target: 'المخزون المستهدف',
    recommendation: 'كمية إعادة التوريد المقترحة',
    days: 'أيام',
    empty: 'لم يتم العثور على أصناف مطابقة',
    note: 'هذه توصيات النظام. يتم إنشاء أوامر التوريد الفعلية بشكل منفصل بعد الحصول على موافقة بشرية.',
  },
} satisfies Record<Language, Record<string, string>>

interface ReplenishmentProps {
  language: Language
}

export default function Replenishment({ language }: ReplenishmentProps) {
  const t = translations[language]

  const [data, setData] = useState<ReplenishmentResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [marketplace, setMarketplace] = useState('ALL')
  const [onlyRequired, setOnlyRequired] = useState(true)

  const numberLocale = language === 'ar' ? 'ar' : language === 'en' ? 'en' : 'ru-RU'

  const loadData = async () => {
    try {
      setLoading(true)
      setError('')

      const response = await fetch('/api/v1/replenishment/overview')

      if (!response.ok) {
        throw new Error(`${t.error}: ${response.status}`)
      }

      const result: ReplenishmentResponse = await response.json()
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

  const recommendations = (data?.recommendations ?? []).filter((item) => {
    const matchesSearch = item.sku.toLowerCase().includes(search.toLowerCase())
    const matchesMarketplace =
      marketplace === 'ALL' || item.marketplace === marketplace
    const matchesQuantity = !onlyRequired || item.replenishment_quantity > 0

    return matchesSearch && matchesMarketplace && matchesQuantity
  })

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
          <p>{t.subtitle}</p>
        </div>
        <button className="operational-refresh" onClick={() => void loadData()}>
          {t.refresh}
        </button>
      </div>

      <div className="operational-kpis">
        <div className="operational-kpi">
          <span>{t.totalProducts}</span>
          <strong>{data.total_products}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.required}</span>
          <strong className="operational-warning">
            {data.products_to_replenish}
          </strong>
        </div>
        <div className="operational-kpi">
          <span>{t.totalQuantity}</span>
          <strong>{formatNumber(data.total_replenishment_quantity)}</strong>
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

        <label className="operational-checkbox">
          <input
            type="checkbox"
            checked={onlyRequired}
            onChange={(event) => setOnlyRequired(event.target.checked)}
          />
          {t.onlyRequired}
        </label>
      </div>

      <div className="operational-table-wrap">
        <table className="operational-table">
          <thead>
            <tr>
              <th>{t.marketplace}</th>
              <th>{t.sku}</th>
              <th>{t.available}</th>
              <th>{t.safety}</th>
              <th>{t.dailyDemand}</th>
              <th>{t.leadTime}</th>
              <th>{t.reviewPeriod}</th>
              <th>{t.target}</th>
              <th>{t.recommendation}</th>
            </tr>
          </thead>
          <tbody>
            {recommendations.map((item) => (
              <tr key={`${item.marketplace}-${item.sku}`}>
                <td>
                  <span className={`marketplace-badge ${item.marketplace.toLowerCase()}`}>
                    {item.marketplace}
                  </span>
                </td>
                <td><strong>{item.sku}</strong></td>
                <td>{formatNumber(item.available_stock)}</td>
                <td>{formatNumber(item.safety_stock)}</td>
                <td>{formatNumber(item.average_daily_demand)}</td>
                <td>{item.lead_time_days} {t.days}</td>
                <td>{item.review_period_days} {t.days}</td>
                <td>{formatNumber(item.target_stock)}</td>
                <td>
                  <strong className={item.replenishment_quantity > 0 ? 'operational-warning' : ''}>
                    {formatNumber(item.replenishment_quantity)}
                  </strong>
                </td>
              </tr>
            ))}

            {recommendations.length === 0 && (
              <tr>
                <td colSpan={9} className="operational-empty">
                  {t.empty}
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <p className="operational-note">
        {t.note}
      </p>
    </section>
  )
}

