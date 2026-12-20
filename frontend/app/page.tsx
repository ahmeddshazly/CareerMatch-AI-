import { ServiceStatus } from "../components/service-status";

export default function Home() {
	return (
		<main>
			<p className="eyebrow">Project foundation</p>
			<h1>CareerMatch AI</h1>
			<p>
				A workspace for evidence-based career decisions. Development is
				underway.
			</p>
			<ServiceStatus />
		</main>
	);
}
