import React, { useState } from 'react';
import {
  Search,
  Filter,
  Plus,
  Upload,
  Download,
  Trash2,
  Pencil,
  MapPin,
  RotateCcw
} from 'lucide-react';
import { Order } from '../types';
import { createOrder, updateOrder, deleteOrder, uploadOrdersCsv, resetDefaultOrders } from '../api';
import { ModalDialog } from '../components/ModalDialog';

interface OrdersManagementProps {
  orders: Order[];
  onRefresh: () => Promise<void>;
}

export const OrdersManagement: React.FC<OrdersManagementProps> = ({ orders, onRefresh }) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [priorityFilter, setPriorityFilter] = useState('ALL');
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [editingOrder, setEditingOrder] = useState<Order | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');

  // Form state for new order
  const [newOrder, setNewOrder] = useState<Partial<Order>>({
    id: `ORD-${String(orders.length + 1).padStart(3, '0')}`,
    customer_name: '',
    address: '',
    latitude: 37.775,
    longitude: -122.418,
    demand: 3.0,
    priority: 'normal',
    time_window_start: 60,
    time_window_end: 240,
    service_duration: 10
  });

  const filteredOrders = orders.filter((o) => {
    const matchesSearch =
      o.id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      o.customer_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      o.address.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesStatus = statusFilter === 'ALL' || o.status === statusFilter;
    const matchesPriority = priorityFilter === 'ALL' || o.priority === priorityFilter;
    return matchesSearch && matchesStatus && matchesPriority;
  });

  const openEditOrder = (order: Order) => {
    setEditingOrder(order);
    setNewOrder({ ...order });
    setErrorMessage('');
    setIsAddModalOpen(true);
  };

  const closeOrderModal = () => {
    setIsAddModalOpen(false);
    setEditingOrder(null);
    setErrorMessage('');
  };

  const handleSaveOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMessage('');
    setIsSubmitting(true);
    try {
      if (editingOrder) {
        await updateOrder(editingOrder.id, newOrder);
      } else {
        await createOrder(newOrder);
      }
      closeOrderModal();
      await onRefresh();
    } catch (err: any) {
      setErrorMessage(err.message || `Failed to ${editingOrder ? 'update' : 'create'} order`);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (confirm(`Are you sure you want to delete order ${id}?`)) {
      try {
        await deleteOrder(id);
        await onRefresh();
      } catch (err) {
        console.error(err);
      }
    }
  };

  const handleCsvUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      try {
        const result = await uploadOrdersCsv(file);
        await onRefresh();
        const message = [
          `Imported ${result.imported_count} order(s).`,
          result.skipped_count ? `Skipped ${result.skipped_count} row(s):\n${result.warnings.join('\n')}` : ''
        ].filter(Boolean).join('\n');
        alert(message);
      } catch (err: any) {
        alert(err.message || 'Failed to import CSV');
      } finally {
        e.target.value = '';
      }
    }
  };

  const handleExportCsv = () => {
    const headers = ['id,customer_name,address,latitude,longitude,demand,priority,time_window_start,time_window_end,service_duration,status'];
    const rows = orders.map(o =>
      `"${o.id}","${o.customer_name}","${o.address}",${o.latitude},${o.longitude},${o.demand},"${o.priority}",${o.time_window_start},${o.time_window_end},${o.service_duration},"${o.status}"`
    );
    const csvContent = 'data:text/csv;charset=utf-8,' + [headers, ...rows].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', 'last_mile_orders.csv');
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="space-y-6">
      {/* Header and Actions */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl">
        <div>
          <h2 className="text-xl font-bold text-slate-100">Order Management</h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Manage customer delivery packages, time windows, priorities, and import CSV bulk orders.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            onClick={() => {
              setEditingOrder(null);
              setNewOrder({
                id: `ORD-${String(orders.length + 1).padStart(3, '0')}`,
                customer_name: '',
                address: '',
                latitude: 37.775,
                longitude: -122.418,
                demand: 3.0,
                priority: 'normal',
                time_window_start: 60,
                time_window_end: 240,
                service_duration: 10
              });
              setErrorMessage('');
              setIsAddModalOpen(true);
            }}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold shadow-lg shadow-cyan-950/60 transition-colors"
          >
            <Plus className="w-4 h-4" />
            <span>Add New Order</span>
          </button>

          <label htmlFor="orders-csv-import" className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold border border-slate-700 transition-colors cursor-pointer">
            <Upload className="w-3.5 h-3.5 text-cyan-400" />
            <span>Import CSV</span>
            <input id="orders-csv-import" name="csv_file" type="file" accept=".csv" onChange={handleCsvUpload} className="hidden" />
          </label>

          <button
            onClick={handleExportCsv}
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold border border-slate-700 transition-colors"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export CSV</span>
          </button>

          <button
            onClick={async () => { await resetDefaultOrders(); await onRefresh(); }}
            className="p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-slate-200 border border-slate-700 transition-colors"
            title="Reset to 30 Default Orders"
          >
            <RotateCcw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="relative flex-1 min-w-[240px]">
          <Search className="w-4 h-4 absolute left-3 top-2.5 text-slate-500" />
          <input
            id="orders-search"
            name="orders_search"
            aria-label="Search orders"
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search by order ID, customer name, or street address..."
            className="w-full pl-9 pr-4 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-200 placeholder-slate-500 focus:outline-none focus:border-cyan-500"
          />
        </div>

        <div className="flex items-center gap-3">
          <div className="flex items-center gap-1.5 text-slate-400">
            <Filter className="w-3.5 h-3.5" />
            <label htmlFor="orders-status-filter">Status:</label>
            <select
              id="orders-status-filter"
              name="status_filter"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="px-2.5 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-slate-200 focus:outline-none"
            >
              <option value="ALL">All Statuses</option>
              <option value="pending">Pending</option>
              <option value="assigned">Assigned</option>
              <option value="in_transit">In Transit</option>
              <option value="delivered">Delivered</option>
            </select>
          </div>

          <div className="flex items-center gap-1.5 text-slate-400">
            <label htmlFor="orders-priority-filter">Priority:</label>
            <select
              id="orders-priority-filter"
              name="priority_filter"
              value={priorityFilter}
              onChange={(e) => setPriorityFilter(e.target.value)}
              className="px-2.5 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-slate-200 focus:outline-none"
            >
              <option value="ALL">All Priorities</option>
              <option value="normal">Normal</option>
              <option value="high">High</option>
              <option value="urgent">Urgent</option>
            </select>
          </div>
        </div>
      </div>

      {/* Orders Table */}
      <div className="rounded-xl bg-slate-900 border border-slate-800 shadow-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 bg-slate-950/60 text-slate-400 uppercase tracking-wider font-semibold">
                <th className="py-3 px-4">Order ID</th>
                <th className="py-3 px-4">Customer &amp; Address</th>
                <th className="py-3 px-4">Demand</th>
                <th className="py-3 px-4">Priority</th>
                <th className="py-3 px-4">Time Window</th>
                <th className="py-3 px-4">Service</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Vehicle Assignment</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-sans">
              {filteredOrders.length === 0 ? (
                <tr>
                  <td colSpan={9} className="py-8 text-center text-slate-500">
                    No orders match your filter criteria.
                  </td>
                </tr>
              ) : (
                filteredOrders.map((ord) => (
                  <tr key={ord.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="py-3 px-4 font-mono font-bold text-slate-200">{ord.id}</td>
                    <td className="py-3 px-4">
                      <div className="font-semibold text-slate-200">{ord.customer_name}</div>
                      <div className="text-[11px] text-slate-400 flex items-center gap-1 mt-0.5">
                        <MapPin className="w-3 h-3 text-slate-500 shrink-0" />
                        <span>{ord.address}</span>
                      </div>
                    </td>
                    <td className="py-3 px-4 font-mono font-semibold text-slate-300">{ord.demand} kg</td>
                    <td className="py-3 px-4">
                      {ord.priority === 'urgent' ? (
                        <span className="px-2 py-0.5 rounded bg-rose-950 text-rose-400 border border-rose-800 font-bold text-[10px]">
                          URGENT
                        </span>
                      ) : ord.priority === 'high' ? (
                        <span className="px-2 py-0.5 rounded bg-amber-950 text-amber-400 border border-amber-800 font-bold text-[10px]">
                          HIGH
                        </span>
                      ) : (
                        <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 text-[10px]">
                          NORMAL
                        </span>
                      )}
                    </td>
                    <td className="py-3 px-4 font-mono text-slate-300">
                      {ord.time_window_start}m – {ord.time_window_end}m
                    </td>
                    <td className="py-3 px-4 font-mono text-slate-400">{ord.service_duration} min</td>
                    <td className="py-3 px-4">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${
                        ord.status === 'assigned' || ord.status === 'in_transit'
                          ? 'bg-cyan-950 text-cyan-300 border border-cyan-800'
                          : ord.status === 'delivered'
                          ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                          : 'bg-slate-800 text-slate-400'
                      }`}>
                        {ord.status}
                      </span>
                    </td>
                    <td className="py-3 px-4 font-mono text-xs">
                      {ord.assigned_vehicle_id ? (
                        <span className="text-cyan-400 font-medium">
                          {ord.assigned_vehicle_id} (ETA: +{ord.planned_eta || 0}m)
                        </span>
                      ) : (
                        <span className="text-slate-500 italic">Unassigned</span>
                      )}
                    </td>
                    <td className="py-3 px-4 text-right">
                      <button
                        onClick={() => openEditOrder(ord)}
                        className="p-1 rounded text-slate-500 hover:text-cyan-300 hover:bg-slate-800 transition-colors"
                        title="Edit order"
                        aria-label={`Edit order ${ord.id}`}
                      >
                        <Pencil className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => handleDelete(ord.id)}
                        className="p-1 rounded text-slate-500 hover:text-rose-400 hover:bg-slate-800 transition-colors"
                        title="Delete order"
                        aria-label={`Delete order ${ord.id}`}
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add Order Modal */}
      <ModalDialog isOpen={isAddModalOpen} onClose={closeOrderModal} titleId="order-modal-title" maxWidthClass="max-w-lg">
        <div className="bg-slate-900 border border-slate-700 rounded-2xl w-full shadow-2xl p-6 space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <h1 id="order-modal-title" className="font-bold text-slate-100 text-base">
              {editingOrder ? `Edit Order ${editingOrder.id}` : 'Add Customer Delivery Order'}
            </h1>
            <button
              type="button"
              aria-label="Close dialog"
              onClick={closeOrderModal}
              className="text-slate-400 hover:text-slate-200"
            >
              ✕
            </button>
          </div>

            {errorMessage && (
              <div className="p-3 rounded-lg bg-rose-950/60 border border-rose-800 text-rose-300 text-xs">
                {errorMessage}
              </div>
            )}

            <form onSubmit={handleSaveOrder} className="space-y-3.5 text-xs">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label htmlFor="order-id" className="block text-slate-400 mb-1">Order ID</label>
                  <input
                    id="order-id"
                    name="id"
                    type="text"
                    required
                    disabled={Boolean(editingOrder)}
                    value={newOrder.id}
                    onChange={(e) => setNewOrder({ ...newOrder, id: e.target.value })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100"
                  />
                </div>
                <div>
                  <label htmlFor="order-customer-name" className="block text-slate-400 mb-1">Customer Name</label>
                  <input
                    id="order-customer-name"
                    name="customer_name"
                    type="text"
                    required
                    value={newOrder.customer_name}
                    onChange={(e) => setNewOrder({ ...newOrder, customer_name: e.target.value })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100"
                  />
                </div>
              </div>

              <div>
                <label htmlFor="order-address" className="block text-slate-400 mb-1">Street Address</label>
                <input
                  id="order-address"
                  name="address"
                  type="text"
                  required
                  value={newOrder.address}
                  onChange={(e) => setNewOrder({ ...newOrder, address: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label htmlFor="order-latitude" className="block text-slate-400 mb-1">Latitude</label>
                  <input
                    id="order-latitude"
                    name="latitude"
                    type="number"
                    step="0.0001"
                    required
                    value={newOrder.latitude}
                    onChange={(e) => setNewOrder({ ...newOrder, latitude: parseFloat(e.target.value) })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100"
                  />
                </div>
                <div>
                  <label htmlFor="order-longitude" className="block text-slate-400 mb-1">Longitude</label>
                  <input
                    id="order-longitude"
                    name="longitude"
                    type="number"
                    step="0.0001"
                    required
                    value={newOrder.longitude}
                    onChange={(e) => setNewOrder({ ...newOrder, longitude: parseFloat(e.target.value) })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100"
                  />
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div>
                  <label htmlFor="order-demand" className="block text-slate-400 mb-1">Demand (kg)</label>
                  <input
                    id="order-demand"
                    name="demand"
                    type="number"
                    step="0.5"
                    required
                    value={newOrder.demand}
                    onChange={(e) => setNewOrder({ ...newOrder, demand: parseFloat(e.target.value) })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100"
                  />
                </div>
                <div>
                  <label htmlFor="order-priority" className="block text-slate-400 mb-1">Priority</label>
                  <select
                    id="order-priority"
                    name="priority"
                    value={newOrder.priority}
                    onChange={(e) => setNewOrder({ ...newOrder, priority: e.target.value as any })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100"
                  >
                    <option value="normal">Normal</option>
                    <option value="high">High</option>
                    <option value="urgent">Urgent</option>
                  </select>
                </div>
                <div>
                  <label htmlFor="order-service-duration" className="block text-slate-400 mb-1">Service (min)</label>
                  <input
                    id="order-service-duration"
                    name="service_duration"
                    type="number"
                    required
                    value={newOrder.service_duration}
                    onChange={(e) => setNewOrder({ ...newOrder, service_duration: parseInt(e.target.value) })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label htmlFor="order-window-start" className="block text-slate-400 mb-1">Earliest Time (min from 08:00)</label>
                  <input
                    id="order-window-start"
                    name="time_window_start"
                    type="number"
                    required
                    value={newOrder.time_window_start}
                    onChange={(e) => setNewOrder({ ...newOrder, time_window_start: parseInt(e.target.value) })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100"
                  />
                </div>
                <div>
                  <label htmlFor="order-window-end" className="block text-slate-400 mb-1">Latest Time (min from 08:00)</label>
                  <input
                    id="order-window-end"
                    name="time_window_end"
                    type="number"
                    required
                    value={newOrder.time_window_end}
                    onChange={(e) => setNewOrder({ ...newOrder, time_window_end: parseInt(e.target.value) })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100"
                  />
                </div>
              </div>

              <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={closeOrderModal}
                  className="px-4 py-2 rounded-lg bg-slate-800 text-slate-300 font-medium"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white font-semibold transition-colors disabled:opacity-50"
                >
                  {isSubmitting ? 'Saving...' : editingOrder ? 'Save Changes' : 'Create Order'}
                </button>
              </div>
            </form>
        </div>
      </ModalDialog>
    </div>
  );
};
