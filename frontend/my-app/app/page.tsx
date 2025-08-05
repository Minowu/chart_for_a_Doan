"use client"

import { useState, useEffect, useCallback } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Button } from "@/components/ui/button"
import {
  Cell,
  PieChart,
  Pie,
  ResponsiveContainer,
  Tooltip,
  Legend,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
} from "recharts"
import { BotIcon as Robot, Clock, Filter, Calendar, Search, AlertCircle, RotateCw } from "lucide-react"

const API_BASE_URL = "http://127.0.0.1:8001"

// LocalStorage keys
const STORAGE_KEYS = {
  SELECTED_AMR: "amr-dashboard-selected-amr",
  DATE_TIME_FILTER: "amr-dashboard-datetime-filter",
  ACTIVE_TAB: "amr-dashboard-active-tab",
  AUTO_REFRESH_INTERVAL: "amr-dashboard-auto-refresh-interval", // New storage key
}

// API Response Types
interface AMRListResponse {
  success: boolean
  message: string
  data: string[]
}

interface AMRDurationData {
  amrID: string
  duration_with_no_load: number // seconds
  duration_with_load: number // seconds
  total_duration: number // seconds
  total_tasks: number
  time_range: {
    start_time: string
    end_time: string
  }
}

interface AMRDurationResponse {
  success: boolean
  message: string
  data: AMRDurationData[]
}

// Processed data structure
interface AMRData {
  id: string
  name: string
  withLoad: number // minutes
  withoutLoad: number // minutes
  totalOperationTime: number // minutes
  withLoadPercentage: number
  withoutLoadPercentage: number
}

interface DateTimeFilter {
  fromDate: string
  toDate: string
  fromTime: string
  toTime: string
}

// Helper functions for localStorage
interface LocalStorageValue {
  value: string | number | DateTimeFilter
}

const saveToLocalStorage = (key: string, value: LocalStorageValue["value"]) => {
  try {
    if (typeof window !== "undefined") {
      localStorage.setItem(key, JSON.stringify(value))
    }
  } catch (error) {
    console.warn("Failed to save to localStorage:", error)
  }
}

const loadFromLocalStorage = <T extends LocalStorageValue["value"]>(key: string, defaultValue: T): T => {
  try {
    if (typeof window !== "undefined") {
      const saved = localStorage.getItem(key)
      return saved ? JSON.parse(saved) : defaultValue
    }
  } catch (error) {
    console.warn("Failed to load from localStorage:", error)
  }
  return defaultValue
}

const getDefaultDateTimeFilter = (): DateTimeFilter => ({
  fromDate: new Date().toISOString().split("T")[0],
  toDate: new Date().toISOString().split("T")[0],
  fromTime: "00:00",
  toTime: "23:59",
})

export default function AMRDashboard() {
  const [amrList, setAmrList] = useState<string[]>([])
  const [selectedAMR, setSelectedAMR] = useState<string>(loadFromLocalStorage(STORAGE_KEYS.SELECTED_AMR, "all"))
  const [dateTimeFilter, setDateTimeFilter] = useState<DateTimeFilter>(
    loadFromLocalStorage(STORAGE_KEYS.DATE_TIME_FILTER, getDefaultDateTimeFilter()),
  )
  const [activeTab, setActiveTab] = useState<string>(loadFromLocalStorage(STORAGE_KEYS.ACTIVE_TAB, "movement"))
  const [autoRefreshInterval, setAutoRefreshInterval] = useState<number>(
    loadFromLocalStorage(STORAGE_KEYS.AUTO_REFRESH_INTERVAL, 0), // 0 means off
  )
  const [amrData, setAmrData] = useState<AMRData[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string>("")
  const [validationErrors, setValidationErrors] = useState<{
    dateError?: string
    timeError?: string
  }>({})

  // Save filters to localStorage whenever they change
  useEffect(() => {
    saveToLocalStorage(STORAGE_KEYS.SELECTED_AMR, selectedAMR)
  }, [selectedAMR])

  useEffect(() => {
    saveToLocalStorage(STORAGE_KEYS.DATE_TIME_FILTER, dateTimeFilter)
  }, [dateTimeFilter])

  useEffect(() => {
    saveToLocalStorage(STORAGE_KEYS.ACTIVE_TAB, activeTab)
  }, [activeTab])

  useEffect(() => {
    saveToLocalStorage(STORAGE_KEYS.AUTO_REFRESH_INTERVAL, autoRefreshInterval)
  }, [autoRefreshInterval])

  // Fetch AMR List
  const fetchAMRList = async (): Promise<string[]> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/amr_list`)
      const data: AMRListResponse = await response.json()

      if (data.success) {
        return data.data
      } else {
        throw new Error(data.message || "Failed to fetch AMR list")
      }
    } catch (error) {
      console.error("Error fetching AMR list:", error)
      throw error
    }
  }

  // Fetch AMR Duration Data
  const fetchAMRData = async (amrIds: string[], dateTimeFilter: DateTimeFilter): Promise<AMRData[]> => {
    try {
      // Format datetime for API
      const startTime = `${dateTimeFilter.fromDate} ${dateTimeFilter.fromTime}:00`
      const endTime = `${dateTimeFilter.toDate} ${dateTimeFilter.toTime}:00`
      const amrIdsParam = amrIds.join(",")

      const url = `${API_BASE_URL}/api/amrs/total-duration?start_time=${encodeURIComponent(startTime)}&end_time=${encodeURIComponent(endTime)}&amr_ids=${encodeURIComponent(amrIdsParam)}`

      const response = await fetch(url)
      const data: AMRDurationResponse = await response.json()

      if (data.success) {
        // Convert seconds to minutes and calculate percentages
        return data.data.map((item) => {
          const withLoadMinutes = Math.round(item.duration_with_load / 60)
          const withoutLoadMinutes = Math.round(item.duration_with_no_load / 60)
          const totalMinutes = Math.round(item.total_duration / 60)

          const withLoadPercentage = totalMinutes > 0 ? (withLoadMinutes / totalMinutes) * 100 : 0
          const withoutLoadPercentage = totalMinutes > 0 ? (withoutLoadMinutes / totalMinutes) * 100 : 0

          return {
            id: item.amrID,
            name: item.amrID,
            withLoad: withLoadMinutes,
            withoutLoad: withoutLoadMinutes,
            totalOperationTime: totalMinutes,
            withLoadPercentage: Math.round(withLoadPercentage * 10) / 10,
            withoutLoadPercentage: Math.round(withoutLoadPercentage * 10) / 10,
          }
        })
      } else {
        throw new Error(data.message || "Failed to fetch AMR data")
      }
    } catch (error) {
      console.error("Error fetching AMR data:", error)
      throw error
    }
  }

  useEffect(() => {
    const loadAMRList = async () => {
      try {
        setLoading(true)
        setError("")
        const list = await fetchAMRList()
        setAmrList(list)
      } catch (error) {
        setError("Không thể tải danh sách AMR. Vui lòng kiểm tra kết nối API.")
        console.error("Failed to load AMR list:", error)
      } finally {
        setLoading(false)
      }
    }
    loadAMRList()
  }, [])

  const validateDateTime = (): boolean => {
    const errors: { dateError?: string; timeError?: string } = {}

    // Validate dates
    const fromDate = new Date(dateTimeFilter.fromDate)
    const toDate = new Date(dateTimeFilter.toDate)

    if (toDate < fromDate) {
      errors.dateError = "Đến ngày không được trước Từ ngày"
    }

    // Validate times (only if same date)
    if (dateTimeFilter.fromDate === dateTimeFilter.toDate) {
      const fromTime = dateTimeFilter.fromTime
      const toTime = dateTimeFilter.toTime

      if (toTime < fromTime) {
        errors.timeError = "Đến giờ không được trước Từ giờ (cùng ngày)"
      }
    }

    setValidationErrors(errors)
    return Object.keys(errors).length === 0
  }

  const handleSearch = useCallback(async () => {
    if (!validateDateTime()) {
      return
    }

    if (amrList.length === 0) {
      setError("Danh sách AMR chưa được tải. Vui lòng thử lại.")
      return
    }

    setLoading(true)
    setError("")

    try {
      const amrIds = selectedAMR === "all" ? amrList : [selectedAMR]
      const data = await fetchAMRData(amrIds, dateTimeFilter)
      setAmrData(data)
    } catch (error) {
      setError("Không thể tải dữ liệu AMR. Vui lòng kiểm tra kết nối API và thử lại.")
      console.error("Error loading data:", error)
    } finally {
      setLoading(false)
    }
  }, [validateDateTime, amrList, selectedAMR, dateTimeFilter]) // Added missing dependencies

  // Auto-refresh effect
  useEffect(() => {
    let intervalId: NodeJS.Timeout | null = null
    if (autoRefreshInterval > 0) {
      intervalId = setInterval(handleSearch, autoRefreshInterval * 1000)
    }

    return () => {
      if (intervalId) {
        clearInterval(intervalId)
      }
    }
  }, [autoRefreshInterval, selectedAMR, dateTimeFilter, amrList, handleSearch]) // Added handleSearch

  useEffect(() => {
    if (amrList.length > 0) {
      handleSearch()
    }
  }, [selectedAMR, amrList])

  const preparePieData = (data: AMRData) => [
    { name: "Có hàng", value: data.withLoad, color: "#0088FE" },
    { name: "Không hàng", value: data.withoutLoad, color: "#FF6B6B" },
  ]

  const formatTime = (minutes: number) => {
    const hours = Math.floor(minutes / 60)
    const mins = minutes % 60
    return `${hours}h ${mins}m`
  }

  const handleDateTimeChange = (field: keyof DateTimeFilter, value: string) => {
    setDateTimeFilter((prev) => ({
      ...prev,
      [field]: value,
    }))

    // Clear errors when user changes values
    setValidationErrors({})
  }

  const preparePieDataForGrid = (data: AMRData) => [
    { name: "Có hàng", value: data.withLoad, color: "#0088FE" },
    { name: "Không hàng", value: data.withoutLoad, color: "#FF6B6B" },
  ]

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 p-2 lg:p-4 xl:p-6 2xl:p-8">
      <div className="max-w-full mx-auto space-y-4 xl:space-y-6">
        {/* Header */}
        <div className="text-center space-y-2">
          <h1 className="text-2xl lg:text-4xl xl:text-5xl 2xl:text-6xl font-bold text-slate-800 flex items-center justify-center gap-3">
            <Robot className="h-5 w-5 sm:h-6 sm:w-6 md:h-8 md:w-8 lg:h-10 lg:w-10 xl:h-12 xl:w-12 2xl:h-16 2xl:w-16 text-blue-600" />
            Bảng điều khiển AMR
          </h1>
          <p className="text-slate-600 text-base lg:text-lg xl:text-xl 2xl:text-2xl">
            Theo dõi hoạt động và hiệu suất robot tự động
          </p>
        </div>

        {/* Error Display */}
        {error && (
          <Card className="shadow-lg border-red-200 bg-red-50">
            <CardContent className="flex items-center gap-3 p-4">
              <AlertCircle className="h-5 w-5 text-red-600 flex-shrink-0" />
              <p className="text-red-700">{error}</p>
            </CardContent>
          </Card>
        )}

        {/* Filters */}
        <Card className="shadow-lg">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-xl lg:text-2xl">
              <Filter className="h-5 w-5 lg:h-6 lg:w-6" />
              Bộ lọc
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* Date and Time Range */}
            <div className="space-y-4">
              <Label className="text-sm font-medium text-slate-700 flex items-center gap-2">
                <Calendar className="h-4 w-4 lg:h-6 lg:w-6" />
                Khoảng thời gian
              </Label>

              {/* Error Messages */}
              {(validationErrors.dateError || validationErrors.timeError) && (
                <div className="bg-red-50 border border-red-200 rounded-md p-3 space-y-1">
                  {validationErrors.dateError && (
                    <p className="text-sm text-red-600 flex items-center gap-2">
                      <span className="w-2 h-2 bg-red-500 rounded-full"></span>
                      {validationErrors.dateError}
                    </p>
                  )}
                  {validationErrors.timeError && (
                    <p className="text-sm text-red-600 flex items-center gap-2">
                      <span className="w-2 h-2 bg-red-500 rounded-full"></span>
                      {validationErrors.timeError}
                    </p>
                  )}
                </div>
              )}

              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-5 xl:grid-cols-6 gap-4 items-end">
                <div className="space-y-2">
                  <Label className="text-xs text-slate-600">Chọn Robot AMR</Label>
                  <Select value={selectedAMR} onValueChange={setSelectedAMR} disabled={loading || amrList.length === 0}>
                    <SelectTrigger className="h-10 text-sm xl:h-12 xl:text-base">
                      <SelectValue placeholder="Chọn robot" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="all">Tất cả robot</SelectItem>
                      {amrList.map((amr) => (
                        <SelectItem key={amr} value={amr}>
                          {amr}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label className="text-xs text-slate-600">Từ ngày</Label>
                  <Input
                    type="date"
                    value={dateTimeFilter.fromDate}
                    onChange={(e) => handleDateTimeChange("fromDate", e.target.value)}
                    className="h-10 xl:h-12"
                  />
                </div>

                <div className="space-y-2">
                  <Label className="text-xs text-slate-600">Đến ngày</Label>
                  <Input
                    type="date"
                    value={dateTimeFilter.toDate}
                    onChange={(e) => handleDateTimeChange("toDate", e.target.value)}
                    className="h-10 xl:h-12"
                  />
                </div>

                <div className="space-y-2">
                  <Label className="text-xs text-slate-600">Từ giờ</Label>
                  <Input
                    type="time"
                    value={dateTimeFilter.fromTime}
                    onChange={(e) => handleDateTimeChange("fromTime", e.target.value)}
                    className="h-10 xl:h-12"
                  />
                </div>

                <div className="space-y-2">
                  <Label className="text-xs text-slate-600">Đến giờ</Label>
                  <Input
                    type="time"
                    value={dateTimeFilter.toTime}
                    onChange={(e) => handleDateTimeChange("toTime", e.target.value)}
                    className="h-10 xl:h-12"
                  />
                </div>

                <div className="space-y-2">
                  <Label className="text-xs text-slate-600 opacity-0">Tìm kiếm</Label>
                  <Button
                    onClick={handleSearch}
                    className="w-full h-10 xl:h-12"
                    disabled={loading || Object.keys(validationErrors).length > 0 || amrList.length === 0}
                  >
                    <Search className="h-4 w-4 mr-2" />
                    {loading ? "Đang tìm..." : "Tìm kiếm"}
                  </Button>
                </div>

                {/* Manual Refresh Button */}
                <div className="space-y-2">
                  <Label className="text-xs text-slate-600 opacity-0">Làm mới</Label>
                  <Button
                    onClick={handleSearch}
                    className="w-full h-10 xl:h-12 bg-transparent"
                    variant="outline"
                    disabled={loading || Object.keys(validationErrors).length > 0 || amrList.length === 0}
                  >
                    <RotateCw className="h-4 w-4 mr-2" />
                    Làm mới
                  </Button>
                </div>

                {/* Auto Refresh Interval */}
                <div className="space-y-2">
                  <Label className="text-xs text-slate-600">Tự động làm mới</Label>
                  <Select
                    value={String(autoRefreshInterval)}
                    onValueChange={(value) => setAutoRefreshInterval(Number(value))}
                  >
                    <SelectTrigger className="h-10 text-sm xl:h-12 xl:text-base">
                      <SelectValue placeholder="Tắt" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="0">Tắt</SelectItem>
                      <SelectItem value="15">15 giây</SelectItem>
                      <SelectItem value="30">30 giây</SelectItem>
                      <SelectItem value="60">1 phút</SelectItem>
                      <SelectItem value="300">5 phút</SelectItem>
                      <SelectItem value="600">10 phút</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Main Content */}
        <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-2 h-12 sm:h-14 text-sm sm:text-base lg:text-lg">
            <TabsTrigger value="movement" className="flex items-center gap-2">
              <Robot className="h-4 w-4 lg:h-5 lg:w-5" />
              Thời gian di chuyển
            </TabsTrigger>
            <TabsTrigger value="operation" className="flex items-center gap-2">
              <Clock className="h-4 w-4 lg:h-5 lg:w-5" />
              Thời gian hoạt động
            </TabsTrigger>
          </TabsList>

          {/* Page 1: Movement Time */}
          <TabsContent value="movement" className="space-y-6">
            {loading ? (
              <Card className="shadow-lg">
                <CardContent className="flex items-center justify-center h-96">
                  <div className="text-center space-y-4">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
                    <p className="text-slate-600">Đang tải dữ liệu...</p>
                  </div>
                </CardContent>
              </Card>
            ) : amrData.length === 0 ? (
              <Card className="shadow-lg">
                <CardContent className="flex items-center justify-center h-96">
                  <div className="text-center space-y-4">
                    <AlertCircle className="h-12 w-12 text-slate-400 mx-auto" />
                    <p className="text-slate-600">Không có dữ liệu trong khoảng thời gian đã chọn</p>
                  </div>
                </CardContent>
              </Card>
            ) : selectedAMR === "all" ? (
              // All Robots - 3x2 Grid Layout
              <div className="space-y-4">
                <div className="text-center">
                  <h2 className="text-xl lg:text-2xl font-semibold text-slate-800">Thời gian di chuyển tất cả robot</h2>
                  <p className="text-slate-600">
                    Từ {dateTimeFilter.fromDate} {dateTimeFilter.fromTime} đến {dateTimeFilter.toDate}{" "}
                    {dateTimeFilter.toTime}
                  </p>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6">
                  {amrData.map((robot) => (
                    <Card key={robot.id} className="shadow-lg">
                      <CardContent>
                        <div className="h-48 sm:h-56 md:h-64 lg:h-72 xl:h-80 2xl:h-80">
                          <ResponsiveContainer width="100%" height="100%">
                            <PieChart>
                              <Pie
                                data={preparePieDataForGrid(robot)}
                                cx="50%"
                                cy="50%"
                                outerRadius={80}
                                fill="#8884d8"
                                dataKey="value"
                                label={({ value, percent }) => {
                                  const pct = ((percent ?? 0) * 100).toFixed(1)
                                  return `${formatTime(value ?? 0)} (${pct}%)`
                                }}
                                labelLine={false}
                              >
                                {preparePieDataForGrid(robot).map((entry, entryIndex) => (
                                  <Cell key={`cell-${entryIndex}`} fill={entry.color} />
                                ))}
                              </Pie>
                              <Tooltip formatter={(value: number) => formatTime(value)} />
                              <Legend />
                            </PieChart>
                          </ResponsiveContainer>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </div>
            ) : (
              // Single Robot - Large Full Screen Chart
              <Card className="shadow-lg">
                <CardHeader>
                  <CardTitle className="text-xl lg:text-3xl text-center">
                    Thời gian di chuyển - {amrData[0]?.name}
                  </CardTitle>
                  <CardDescription className="text-center text-lg">
                    Tỉ lệ thời gian di chuyển có hàng và không hàng
                    <br />
                    <span className="text-sm text-slate-500">
                      Tổng thời gian: {formatTime(amrData[0]?.totalOperationTime || 0)}
                    </span>
                    <br />
                    <span className="text-sm text-slate-500">
                      Từ {dateTimeFilter.fromDate} {dateTimeFilter.fromTime} đến {dateTimeFilter.toDate}{" "}
                      {dateTimeFilter.toTime}
                    </span>
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="h-[300px] sm:h-[400px] md:h-[500px] lg:h-[600px] xl:h-[700px]">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={preparePieData(amrData[0])}
                          cx="50%"
                          cy="50%"
                          outerRadius={200}
                          fill="#8884d8"
                          dataKey="value"
                          label={({ value, percent }) => {
                            const safeValue = value ?? 0; // Đảm bảo không undefined
                            const pct = ((percent ?? 0) * 100).toFixed(1);
                            return `${formatTime(safeValue)} (${pct}%)`;
                          }}
                          labelLine={false}
                        >
                          {preparePieData(amrData[0]).map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={entry.color} />
                          ))}
                        </Pie>
                        <Tooltip formatter={(value: number) => formatTime(value)} />
                        <Legend />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* Page 2: Operation Time */}
          <TabsContent value="operation" className="space-y-6">
            {loading ? (
              <Card className="shadow-lg">
                <CardContent className="flex items-center justify-center h-96">
                  <div className="text-center space-y-4">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
                    <p className="text-slate-600">Đang tải dữ liệu...</p>
                  </div>
                </CardContent>
              </Card>
            ) : amrData.length === 0 ? (
              <Card className="shadow-lg">
                <CardContent className="flex items-center justify-center h-96">
                  <div className="text-center space-y-4">
                    <AlertCircle className="h-12 w-12 text-slate-400 mx-auto" />
                    <p className="text-slate-600">Không có dữ liệu trong khoảng thời gian đã chọn</p>
                  </div>
                </CardContent>
              </Card>
            ) : (
              <div className="space-y-6">
                {/* Chia AMR data thành chunks của 7 */}
                {Array.from({ length: Math.ceil(amrData.length / 7) }, (_, chunkIndex) => {
                  const startIndex = chunkIndex * 7
                  const endIndex = Math.min(startIndex + 7, amrData.length)
                  const chunkData = amrData.slice(startIndex, endIndex)

                  return (
                    <Card key={chunkIndex} className="shadow-lg">
                      <CardHeader>
                        <CardTitle className="text-xl lg:text-2xl">
                          Thời gian tổng hoạt động {chunkIndex > 0 ? `(Nhóm ${chunkIndex + 1})` : ""}
                        </CardTitle>
                        <CardDescription>
                          {selectedAMR === "all" ? "Tất cả robot AMR" : `Robot ${selectedAMR}`}
                          <br />
                          <span className="text-sm text-slate-500">
                            Từ {dateTimeFilter.fromDate} {dateTimeFilter.fromTime} đến {dateTimeFilter.toDate}{" "}
                            {dateTimeFilter.toTime}
                          </span>
                        </CardDescription>
                      </CardHeader>
                      <CardContent>
                        <div className="h-64 sm:h-72 md:h-80 lg:h-96">
                          <ResponsiveContainer width="100%" height="100%">
                            <BarChart
                              data={chunkData}
                              margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
                              barCategoryGap="20%"
                              maxBarSize={80}
                            >
                              <CartesianGrid strokeDasharray="3 3" />
                              <XAxis
                                dataKey="name"
                                tick={{ fontSize: 12 }}
                                interval={0}
                                angle={-45}
                                textAnchor="end"
                                height={80}
                              />
                              <YAxis tick={{ fontSize: 12 }} tickFormatter={(value) => `${Math.floor(value / 60)}h`} />
                              <Tooltip
                                formatter={(value: number) => [formatTime(value), "Thời gian hoạt động"]}
                                labelFormatter={(label) => `Robot: ${label}`}
                              />
                              <Bar dataKey="totalOperationTime" fill="#8884d8" radius={[4, 4, 0, 0]} maxBarSize={80} />
                            </BarChart>
                          </ResponsiveContainer>
                        </div>
                      </CardContent>
                    </Card>
                  )
                })}
              </div>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
