import { Component, onWillStart, proxy } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class BayDashboard extends Component {
    static template = "bingebay.Dashboard";
    setup() {
        this.action = useService("action");
        this.orm = useService("orm");
        this.state = proxy({ data: null, error: "", busy: false });
        onWillStart(() => { void this.refresh(); });
    }

    async refresh(event) {
        event?.preventDefault();
        if (this.state.busy) return;
        this.state.busy = true;
        this.state.error = "";
        const form = event && new FormData(event.currentTarget);
        try {
            this.state.data = await this.orm.call("bay.expense", "dashboard",
                [form?.get("start") || false, form?.get("end") || false]);
        } catch {
            this.state.error = "Unable to load the report. Check dates and finance permissions.";
            this.state.data = null;
        } finally {
            this.state.busy = false;
        }
    }
}
registry.category("actions").add("bingebay.dashboard", BayDashboard);
