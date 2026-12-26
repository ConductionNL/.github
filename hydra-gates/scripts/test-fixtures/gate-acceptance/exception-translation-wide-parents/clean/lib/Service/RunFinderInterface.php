<?php
/**
 * Run finder contract.
 *
 * @license EUPL-1.2
 * @copyright Conduction
 */

namespace OCA\Fx49\Service;

interface RunFinderInterface extends
	RunAuditInterface,
	RunCountInterface,
	RunExportInterface,
	RunFacetInterface,
	RunLabelInterface,
	RunListInterface,
	RunPageInterface,
	RunSortInterface,
	RunReaderInterface
{
}
