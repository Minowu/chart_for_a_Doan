"use client"

import { useState, useEffect } from "react"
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
import { BotIcon as Robot, Clock, Filter, Calendar, Search, AlertCircle } from "lucide-react"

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

const COLORS = ["#0088FE", "#00C49F", "#FFBB28", "#FF8042", "#8884D8", "#82CA9D"]

export default function AMRDashboard() {
  const [amrList, setAmrList] = useState<string[]>([])
  const [selectedAMR, setSelectedAMR] = useState<string>("all")
  const [dateTimeFilter, setDateTimeFilter] = useState<DateTimeFilter>({
    fromDate: new Date().toISOString().split("T")[0],
    toDate: new Date().toISOString().split("T")[0],
    fromTime: "00:00",
    toTime: "23:59",
  })
  const [amrData, setAmrData] = useState<AMRData[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string>("")
  const [validationErrors, setValidationErrors] = useState<{
    dateError?: string
    timeError?: string
  }>({})

  // Fetch AMR List
  const fetchAMRList = async (): Promise<string[]> => {
    try {
      const response = await fetch("http://127.0.0.1:8000/api/amr_list")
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

      const url = `http://127.0.0.1:8000/api/amrs/total-duration?start_time=${encodeURIComponent(startTime)}&end_time=${encodeURIComponent(endTime)}&amr_ids=${encodeURIComponent(amrIdsParam)}`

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

  const handleSearch = async () => {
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
      let amrIds: string[]

      if (selectedAMR === "all") {
        amrIds = amrList
      } else {
        amrIds = [selectedAMR]
      }

      const data = await fetchAMRData(amrIds, dateTimeFilter)
      setAmrData(data)
    } catch (error) {
      setError("Không thể tải dữ liệu AMR. Vui lòng kiểm tra kết nối API và thử lại.")
      console.error("Error loading data:", error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (amrList.length > 0) {
      handleSearch()
    }
  }, [selectedAMR, amrList])

  const preparePieData = (data: AMRData) => [
    { name: "Có hàng", value: data.withLoad, color: "#0088FE" },
    { name: "Không hàng", value: data.withoutLoad, color: "#FF6B6B" }, // Đổi từ "#00C49F" thành "#FF6B6B"
  ]

  const prepareAggregatedPieData = (dataList: AMRData[]) => {
    const totalWithLoad = dataList.reduce((sum, item) => sum + item.withLoad, 0)
    const totalWithoutLoad = dataList.reduce((sum, item) => sum + item.withoutLoad, 0)
    return [
      { name: "Có hàng", value: totalWithLoad, color: "#0088FE" },
      { name: "Không hàng", value: totalWithoutLoad, color: "#FF6B6B" }, // Đổi từ "#00C49F" thành "#FF6B6B"
    ]
  }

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

  const preparePieDataForGrid = (data: AMRData, robotIndex: number) => [
    { name: "Có hàng", value: data.withLoad, color: COLORS[robotIndex % COLORS.length] },
    { name: "Không hàng", value: data.withoutLoad, color: "#FF6B6B" },
  ]

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 p-2 lg:p-4 xl:p-6 2xl:p-8">
      <div className="max-w-full mx-auto space-y-4 xl:space-y-6">
        {/* Header */}
        <div className="text-center space-y-2">
          <h1 className="text-2xl lg:text-4xl xl:text-5xl 2xl:text-6xl font-bold text-slate-800 flex items-center justify-center gap-3">
            <Robot className="h-6 w-6 lg:h-10 lg:w-10 xl:h-12 xl:w-12 2xl:h-16 2xl:w-16 text-blue-600" />
            Bảng hiệu suất AMR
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
                <Calendar className="h-4 w-4" />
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

              <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-4 items-end">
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
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Main Content */}
        <Tabs defaultValue="movement" className="space-y-6">
          <TabsList className="grid w-full grid-cols-2 h-14 text-base lg:text-lg">
            <TabsTrigger value="movement" className="flex items-center gap-2">
              <Robot className="h-4 w-4 lg:h-5 lg:w-5" />
              Tỉ lệ thời gian di chuyển
            </TabsTrigger>
            <TabsTrigger value="operation" className="flex items-center gap-2">
              <Clock className="h-4 w-4 lg:h-5 lg:w-5" />
              Tổng thời gian hoạt động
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

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {amrData.slice(0, 6).map((robot, index) => (
                    <Card key={robot.id} className="shadow-lg">
                      <CardHeader className="pb-2">
                        <CardTitle className="text-lg lg:text-xl text-center">{robot.name}</CardTitle>
                        <CardDescription className="text-center">
                          Tổng: {formatTime(robot.totalOperationTime)}
                        </CardDescription>
                      </CardHeader>
                      <CardContent>
                        <div className="h-48 lg:h-64 xl:h-72 2xl:h-80">
                          <ResponsiveContainer width="100%" height="100%">
                            <PieChart>
                              <Pie
                                data={preparePieDataForGrid(robot, index)}
                                cx="50%"
                                cy="50%"
                                outerRadius={80}
                                fill="#8884d8"
                                dataKey="value"
                                label={({ value, percent }) => `${formatTime(value)} (${(percent * 100).toFixed(1)}%)`}
                                labelLine={false}
                              >
                                {preparePieDataForGrid(robot, index).map((entry, entryIndex) => (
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
                  <div className="h-[400px] lg:h-[500px] xl:h-[600px] 2xl:h-[700px]">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={preparePieData(amrData[0])}
                          cx="50%"
                          cy="50%"
                          outerRadius={200}
                          fill="#8884d8"
                          dataKey="value"
                          label={({ value, percent }) => `${formatTime(value)} (${(percent * 100).toFixed(1)}%)`}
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
              <Card className="shadow-lg">
                <CardHeader>
                  <CardTitle className="text-xl lg:text-2xl">Thời gian tổng hoạt động</CardTitle>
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
                  <div className="h-80 lg:h-96">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={amrData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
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
                        <Bar dataKey="totalOperationTime" fill="#8884d8" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
