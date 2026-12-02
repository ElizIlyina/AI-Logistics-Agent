
import { useEffect, useState } from 'react'
import type { Language } from '../types'

interface Warehouse {
  marketplace: string
  warehouse_id: string
  total_products: number
  physical_stock: number
  reserved_stock: number
  available_stock: number
  low_stock_products: number
  normal_stock_products: number
}

interface WarehousesResponse {
  total_warehouses: number
  total_products: number
  physical_stock: number
  reserved_stock: number
  available_stock: number
  low_stock_products: number
  warehouses: Warehouse[]
}

const translations = {
  ru: {
    title: 'Складская сеть',
    subtitle: 'Состояние складов и распределение товарных запасов',
    refresh: 'Обновить',
    loading: 'Загрузка данных складов...',
    error: 'Не удалось загрузить данные складов',
    retry: 'Повторить',
    totalWarehouses: 'Всего складов',
    products: 'Товарных позиций',
    physical: 'Физический остаток',
    available: 'Доступный остаток',
    reserved: 'Зарезервировано',
    lowStock: 'Позиции с низким запасом',
    search: 'Поиск по складу...',
    allMarketplaces: 'Все маркетплейсы',
    marketplace: 'Маркетплейс',
    warehouse: 'Склад',
    positions: 'Позиций',
    physicalStock: 'Физический остаток',
    reserve: 'Резерв',
    low: 'Низкий запас',
    normal: 'Нормальный запас',
    empty: 'Склады не найдены',
  },
  en: {
    title: 'Warehouse Network',
    subtitle: 'Warehouse status and inventory distribution',
    refresh: 'Refresh',
    loading: 'Loading warehouse data...',
    error: 'Unable to load warehouse data',
    retry: 'Retry',
    totalWarehouses: 'Total warehouses',
    products: 'Product items',
    physical: 'Physical stock',
    available: 'Available stock',
    reserved: 'Reserved',
    lowStock: 'Low-stock items',
    search: 'Search warehouses...',
    allMarketplaces: 'All marketplaces',
    marketplace: 'Marketplace',
    warehouse: 'Warehouse',
    positions: 'Items',
    physicalStock: 'Physical stock',
    reserve: 'Reserved',
    low: 'Low stock',
    normal: 'Normal stock',
    empty: 'No warehouses found',
  },
  ar: {
    title: 'شبكة المستودعات',
    subtitle: 'حالة المستودعات وتوزيع المخزون',
    refresh: 'تحديث',
    loading: 'جارٍ تحميل بيانات المستودعات...',
    error: 'تعذر تحميل بيانات المستودعات',
    retry: 'إعادة المحاولة',
    totalWarehouses: 'إجمالي المستودعات',
    products: 'أصناف المنتجات',
    physical: 'المخزون الفعلي',
    available: 'المخزون المتاح',
    reserved: 'المخزون المحجوز',
    lowStock: 'أصناف منخفضة المخزون',
    search: 'البحث عن مستودع...',
    allMarketplaces: 'جميع الأسواق',
    marketplace: 'السوق',
    warehouse: 'المستودع',
    positions: 'الأصناف',
    physicalStock: 'المخزون الفعلي',
    reserve: 'المحجوز',
    low: 'مخزون منخفض',
    normal: 'مخزون طبيعي',
    empty: 'لم يتم العثور على مستودعات',
  },
} satisfies Record<Language, Record<string, string>>

interface WarehousesProps {
  language: Language
}

export default function Warehouses({ language }: WarehousesProps) {
  const t = translations[language]

  const [data, setData] = useState<WarehousesResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [marketplace, setMarketplace] = useState('ALL')

  const numberLocale = language === 'ar' ? 'ar' : language === 'en' ? 'en' : 'ru-RU'

  const loadData = async () => {
    try {
      setLoading(true)
      setError('')

      const response = await fetch('/api/v1/warehouses/overview')

      if (!response.ok) {
        throw new Error(`${t.error}: ${response.status}`)
      }

      const result: WarehousesResponse = await response.json()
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

  const formatNumber = (value: number) =>
    value.toLocaleString(numberLocale)

  const filteredWarehouses = (data?.warehouses ?? []).filter((warehouse) => {
    const matchesSearch = warehouse.warehouse_id
      .toLowerCase()
      .includes(search.toLowerCase())

    const matchesMarketplace =
      marketplace === 'ALL' || warehouse.marketplace === marketplace

    return matchesSearch && matchesMarketplace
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
          <span>{t.totalWarehouses}</span>
          <strong>{data.total_warehouses}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.products}</span>
          <strong>{data.total_products}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.physical}</span>
          <strong>{formatNumber(data.physical_stock)}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.available}</span>
          <strong>{formatNumber(data.available_stock)}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.reserved}</span>
          <strong>{formatNumber(data.reserved_stock)}</strong>
        </div>
        <div className="operational-kpi">
          <span>{t.lowStock}</span>
          <strong className={data.low_stock_products > 0 ? 'operational-warning' : ''}>
            {data.low_stock_products}
          </strong>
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
      </div>

      <div className="operational-table-wrap">
        <table className="operational-table">
          <thead>
            <tr>
              <th>{t.marketplace}</th>
              <th>{t.warehouse}</th>
              <th>{t.positions}</th>
              <th>{t.physicalStock}</th>
              <th>{t.reserve}</th>
              <th>{t.available}</th>
              <th>{t.low}</th>
              <th>{t.normal}</th>
            </tr>
          </thead>
          <tbody>
            {filteredWarehouses.map((warehouse) => (
              <tr key={`${warehouse.marketplace}-${warehouse.warehouse_id}`}>
                <td>
                  <span className={`marketplace-badge ${warehouse.marketplace.toLowerCase()}`}>
                    {warehouse.marketplace}
                  </span>
                </td>
                <td><strong>{warehouse.warehouse_id}</strong></td>
                <td>{warehouse.total_products}</td>
                <td>{formatNumber(warehouse.physical_stock)}</td>
                <td>{formatNumber(warehouse.reserved_stock)}</td>
                <td><strong>{formatNumber(warehouse.available_stock)}</strong></td>
                <td>
                  <span className={warehouse.low_stock_products > 0 ? 'operational-warning' : ''}>
                    {warehouse.low_stock_products}
                  </span>
                </td>
                <td>{warehouse.normal_stock_products}</td>
              </tr>
            ))}

            {filteredWarehouses.length === 0 && (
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
