const app = getApp()
const request = require('../../utils/request')

Page({
  data: {
    doctor: {},
    weekSchedules: [],
    scheduleGroups: [],
    showTimeModal: false,
    selectedSchedule: null,
    selectedDate: null,      // YYYY-MM-DD, 用于提交预约
    selectedDateText: '',    // x月x日, 仅用于展示
    timeSlots: [],
    selectedSlotIndex: -1
  },

  onLoad(options) {
    if (options.id) {
      this.loadDoctor(options.id)
      this.loadSchedule(options.id)
    }
  },

  loadDoctor(id) {
    request.get('/doctor/detail', { id })
      .then((res) => {
        const doctor = res.data
        if (doctor.tags) {
          doctor.tagList = doctor.tags.split(',').filter(t => t.trim())
        }
        this.setData({ doctor })
        wx.setNavigationBarTitle({ title: '医生详情' })
      })
  },

  loadSchedule(doctorId) {
    app.get('/doctor/schedule?doctor_id=' + doctorId).then(res => {
      const scheduleGroups = res.data.map(item => {
        const dateRaw = item.date
        const parts = dateRaw.split('-')
        const dateStr = `${parseInt(parts[1])}月${parseInt(parts[2])}日`
        return {
          ...item,
          date_raw: dateRaw,
          date_text: dateStr,
          week: item.is_today ? '今天' : (item.is_tomorrow ? '明天' : item.weekday_text),
        }
      })
      this.setData({ scheduleGroups })
      // 如果需要默认选中第一天，可在此处理
    })
  },

  // 点击预约按钮
  onBook(e) {
    const { schedule, dateRaw, dateText } = e.currentTarget.dataset
    if (!schedule || schedule.left_count <= 0) return

    const timeSlots = this.generateTimeSlots(schedule)

    this.setData({
      showTimeModal: true,
      selectedSchedule: schedule,
      selectedDate: dateRaw,
      selectedDateText: dateText,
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

    const doctor = this.data.doctor
    const schedule = this.data.selectedSchedule
    const slot = this.data.timeSlots[this.data.selectedSlotIndex]
    const dateRaw = this.data.selectedDate

    wx.navigateTo({
      url: `/pages/appointment/appointment?schedule_id=${schedule.id}&doctor_id=${doctor.id}&doctor_name=${encodeURIComponent(doctor.name)}&work_date=${dateRaw}&time_type_text=${schedule.time_type === 1 ? '上午' : '下午'} ${slot.start}`
    })
    this.closeTimeModal()
  }
})
