const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        deptId: '',
        deptName: '',
        doctors: [],
        dateList: [],
        selectedDateIndex: 0,
        showTimeModal: false,
        selectedDoctor: null,
        selectedSchedule: null,
        timeSlots: [],
        selectedSlotIndex: -1
    },

    onLoad(options) {
        if (options.dept_id) {
            this.setData({ deptId: options.dept_id })
        }
        if (options.dept_name) {
            wx.setNavigationBarTitle({ title: options.dept_name })
        }
        this.initDateList()
        this.loadDoctorsWithSchedule()
    },

    // 初始化日期列表
    initDateList() {
        const weekDays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
        const dateList = []
        const today = new Date()

        for (let i = 0; i < 7; i++) {
            const date = new Date(today)
            date.setDate(today.getDate() + i)

            // 转换为 1-7 (周一=1 ... 周日=7)
            let weekday = date.getDay()
            weekday = weekday === 0 ? 7 : weekday

            dateList.push({
                date: this.formatDate(date),
                day: date.getDate(),
                month: date.getMonth() + 1,
                week: i === 0 ? '今天' : (i === 1 ? '明天' : weekDays[date.getDay()]),
                weekday: weekday,  // 1-7
                selected: i === 0
            })
        }
        this.setData({ dateList })
    },

    formatDate(date) {
        const y = date.getFullYear()
        const m = String(date.getMonth() + 1).padStart(2, '0')
        const d = String(date.getDate()).padStart(2, '0')
        return `${y}-${m}-${d}`
    },

    selectDate(e) {
        const index = e.currentTarget.dataset.index
        const dateList = this.data.dateList.map((item, i) => ({
            ...item,
            selected: i === index
        }))
        this.setData({ dateList, selectedDateIndex: index })
        this.matchSchedulesToDate()  // 重新匹配排班
    },

    // 加载医生和排班
    loadDoctorsWithSchedule() {
        const params = {}
        if (this.data.deptId) {
            params.dept_id = this.data.deptId
        }

        request.get('/doctor/list', params)
            .then((res) => {
                const doctors = res.data
                // 为每个医生加载周排班模板
                this.loadSchedulesForDoctors(doctors)
            })
    },

    loadSchedulesForDoctors(doctors) {
        let completed = 0
        doctors.forEach((doc, idx) => {
            request.get('/doctor/schedule', { doctor_id: doc.id })
                .then((res) => {
                    // 保存完整的周排班模板
                    doctors[idx].weekSchedules = res.data
                })
                .catch(() => { })
                .finally(() => {
                    completed++
                    if (completed === doctors.length) {
                        this.setData({ doctors })
                        this.matchSchedulesToDate()  // 匹配当前选中日期
                    }
                })
        })

        if (doctors.length === 0) {
            this.setData({ doctors: [] })
        }
    },

    // 根据当前选中日期匹配排班
    matchSchedulesToDate() {
        const selectedDate = this.data.dateList[this.data.selectedDateIndex]

        const doctors = this.data.doctors.map(doc => {
            const weekCalendar = doc.weekSchedules || []

            // 【核心修改】在新接口返回的日历数组中，通过“日期字符串”查找
            // weekCalendar格式: [{ date: '2026-02-05', schedules: [...] }, ...]
            const dayInfo = weekCalendar.find(d => d.date === selectedDate.date)

            if (dayInfo && dayInfo.schedules) {
                doc.schedule_am = dayInfo.schedules.find(s => s.time_type === 1)
                doc.schedule_pm = dayInfo.schedules.find(s => s.time_type === 2)
            } else {
                doc.schedule_am = null
                doc.schedule_pm = null
            }
            return doc
        })

        this.setData({ doctors })
    },

    goToDetail(e) {
        const doctorId = e.currentTarget.dataset.id
        wx.navigateTo({ url: '/pages/doctor-detail/doctor-detail?id=' + doctorId })
    },

    // 点击预约按钮
    onBook(e) {
        const { doctor, schedule } = e.currentTarget.dataset
        if (!schedule || schedule.left_count <= 0) return

        const timeSlots = this.generateTimeSlots(schedule)

        this.setData({
            showTimeModal: true,
            selectedDoctor: doctor,
            selectedSchedule: schedule,
            timeSlots,
            selectedSlotIndex: -1
        })
    },

    generateTimeSlots(schedule) {
        const slots = []
        const start = schedule.time_type === 1 ? 8 : 14
        const end = schedule.time_type === 1 ? 12 : 18

        for (let h = start; h < end; h++) {
            slots.push({
                start: `${String(h).padStart(2, '0')}:00`,
                end: `${String(h).padStart(2, '0')}:30`,
                selected: false
            })
            slots.push({
                start: `${String(h).padStart(2, '0')}:30`,
                end: `${String(h + 1).padStart(2, '0')}:00`,
                selected: false
            })
        }
        return slots
    },

    selectTimeSlot(e) {
        const index = e.currentTarget.dataset.index
        const timeSlots = this.data.timeSlots.map((item, i) => ({
            ...item,
            selected: i === index
        }))
        this.setData({ timeSlots, selectedSlotIndex: index })
    },

    closeTimeModal() {
        this.setData({ showTimeModal: false })
    },

    confirmBook() {
        if (this.data.selectedSlotIndex < 0) {
            wx.showToast({ title: '请选择时间段', icon: 'none' })
            return
        }

        const doctor = this.data.selectedDoctor
        const schedule = this.data.selectedSchedule
        const slot = this.data.timeSlots[this.data.selectedSlotIndex]
        const selectedDate = this.data.dateList[this.data.selectedDateIndex]

        wx.navigateTo({
            url: `/pages/appointment/appointment?schedule_id=${schedule.id}&doctor_id=${doctor.id}&doctor_name=${encodeURIComponent(doctor.name)}&work_date=${selectedDate.date}&time_type_text=${schedule.time_type === 1 ? '上午' : '下午'} ${slot.start}`
        })
        this.closeTimeModal()
    }
})
